"""
Pruebas unitarias para TaskFlow.
Cubre modelos y vistas principales.
"""

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from projects.models import Project, Task


# ─────────────────────────────────────────
# TESTS DE MODELOS
# ─────────────────────────────────────────

class ProjectModelTest(TestCase):
    """Pruebas para el modelo Project."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
        self.project = Project.objects.create(
            name='Proyecto de Prueba',
            description='Descripción del proyecto de prueba',
            owner=self.user,
            status='active'
        )

    def test_project_str(self):
        """El __str__ debe retornar el nombre del proyecto."""
        self.assertEqual(str(self.project), 'Proyecto de Prueba')

    def test_project_get_progress_sin_tareas(self):
        """Progreso debe ser 0 si no hay tareas."""
        self.assertEqual(self.project.get_progress(), 0)

    def test_project_get_progress_con_tareas(self):
        """Progreso debe calcularse correctamente."""
        Task.objects.create(title='T1', project=self.project, status='done')
        Task.objects.create(title='T2', project=self.project, status='todo')
        Task.objects.create(title='T3', project=self.project, status='done')
        self.assertEqual(self.project.get_progress(), 66)

    def test_project_get_task_counts(self):
        """get_task_counts debe retornar conteos correctos."""
        Task.objects.create(title='T1', project=self.project, status='todo')
        Task.objects.create(title='T2', project=self.project, status='in_progress')
        Task.objects.create(title='T3', project=self.project, status='done')
        counts = self.project.get_task_counts()
        self.assertEqual(counts['total'], 3)
        self.assertEqual(counts['todo'], 1)
        self.assertEqual(counts['in_progress'], 1)
        self.assertEqual(counts['done'], 1)

    def test_project_default_status(self):
        """El estado por defecto debe ser 'active'."""
        self.assertEqual(self.project.status, 'active')

    def test_project_owner_relation(self):
        """El proyecto debe estar relacionado al usuario correcto."""
        self.assertEqual(self.project.owner, self.user)


class TaskModelTest(TestCase):
    """Pruebas para el modelo Task."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser2', password='testpass123')
        self.project = Project.objects.create(
            name='Proyecto Test',
            owner=self.user
        )
        self.task = Task.objects.create(
            title='Tarea de Prueba',
            project=self.project,
            priority='high',
            status='todo'
        )

    def test_task_str(self):
        """El __str__ debe incluir título y proyecto."""
        self.assertIn('Tarea de Prueba', str(self.task))
        self.assertIn('Proyecto Test', str(self.task))

    def test_task_default_priority(self):
        """La prioridad por defecto debe ser 'medium'."""
        task = Task.objects.create(title='Tarea2', project=self.project)
        self.assertEqual(task.priority, 'medium')

    def test_task_default_status(self):
        """El estado por defecto debe ser 'todo'."""
        task = Task.objects.create(title='Tarea3', project=self.project)
        self.assertEqual(task.status, 'todo')

    def test_task_belongs_to_project(self):
        """La tarea debe pertenecer al proyecto correcto."""
        self.assertEqual(self.task.project, self.project)

    def test_cascade_delete(self):
        """Al eliminar el proyecto, sus tareas deben eliminarse."""
        task_id = self.task.pk
        self.project.delete()
        self.assertFalse(Task.objects.filter(pk=task_id).exists())


# ─────────────────────────────────────────
# TESTS DE VISTAS
# ─────────────────────────────────────────

class AuthViewsTest(TestCase):
    """Pruebas para las vistas de autenticación."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )

    def test_login_view_get(self):
        """La vista de login debe responder con 200."""
        response = self.client.get(reverse('accounts:login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/login.html')

    def test_login_correcto(self):
        """Login con credenciales válidas debe redirigir."""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, 302)

    def test_login_incorrecto(self):
        """Login con credenciales inválidas debe mostrar error."""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'testuser',
            'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', None,
            'Por favor, introduzca un nombre de usuario y clave correctos. '
            'Observe que ambos campos pueden ser sensibles a mayúsculas.')

    def test_register_view_get(self):
        """La vista de registro debe responder con 200."""
        response = self.client.get(reverse('accounts:register'))
        self.assertEqual(response.status_code, 200)

    def test_register_nuevo_usuario(self):
        """Registro con datos válidos debe crear usuario y redirigir."""
        response = self.client.post(reverse('accounts:register'), {
            'username': 'newuser',
            'first_name': 'Nuevo',
            'last_name': 'Usuario',
            'email': 'nuevo@test.com',
            'password1': 'TestPass@123',
            'password2': 'TestPass@123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())


class ProjectViewsTest(TestCase):
    """Pruebas para las vistas de proyectos."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='owner', password='testpass123')
        self.other_user = User.objects.create_user(username='other', password='testpass123')
        self.project = Project.objects.create(
            name='Mi Proyecto',
            owner=self.user,
            status='active'
        )
        self.client.login(username='owner', password='testpass123')

    def test_list_requiere_login(self):
        """La lista de proyectos requiere autenticación."""
        self.client.logout()
        response = self.client.get(reverse('projects:list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response['Location'])

    def test_list_muestra_proyectos_del_usuario(self):
        """La lista debe mostrar solo proyectos del usuario autenticado."""
        response = self.client.get(reverse('projects:list'))
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.project, response.context['projects'])

    def test_crear_proyecto(self):
        """Debe poder crear un proyecto correctamente."""
        response = self.client.post(reverse('projects:create'), {
            'name': 'Nuevo Proyecto',
            'description': 'Descripción',
            'status': 'active',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Project.objects.filter(name='Nuevo Proyecto').exists())

    def test_detalle_proyecto(self):
        """Vista de detalle debe funcionar para el propietario."""
        response = self.client.get(reverse('projects:detail', args=[self.project.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['project'], self.project)

    def test_otro_usuario_no_ve_proyecto(self):
        """Otro usuario no debe poder ver el proyecto."""
        self.client.login(username='other', password='testpass123')
        response = self.client.get(reverse('projects:detail', args=[self.project.pk]))
        self.assertEqual(response.status_code, 404)

    def test_eliminar_proyecto(self):
        """Debe poder eliminar un proyecto propio."""
        response = self.client.post(reverse('projects:delete', args=[self.project.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Project.objects.filter(pk=self.project.pk).exists())

    def test_crear_tarea(self):
        """Debe poder crear una tarea en un proyecto."""
        response = self.client.post(
            reverse('projects:task_create', args=[self.project.pk]),
            {
                'title': 'Nueva Tarea',
                'description': 'Descripción de la tarea',
                'priority': 'high',
                'status': 'todo',
            }
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Task.objects.filter(title='Nueva Tarea').exists())

    def test_toggle_tarea(self):
        """El toggle debe cambiar el estado de la tarea."""
        task = Task.objects.create(title='Tarea', project=self.project, status='todo')
        self.client.get(reverse('projects:task_toggle', args=[task.pk]))
        task.refresh_from_db()
        self.assertEqual(task.status, 'in_progress')

    def test_busqueda_proyectos(self):
        """La búsqueda debe filtrar proyectos por nombre."""
        Project.objects.create(name='Otro Proyecto', owner=self.user)
        response = self.client.get(reverse('projects:list') + '?q=Mi')
        self.assertEqual(response.status_code, 200)
        projects = list(response.context['projects'])
        names = [p.name for p in projects]
        self.assertIn('Mi Proyecto', names)
        self.assertNotIn('Otro Proyecto', names)
