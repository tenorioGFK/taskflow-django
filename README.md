# ⬡ TaskFlow — Gestor de Proyectos y Tareas con Django

Aplicación web desarrollada en Django para gestionar proyectos y tareas de forma eficiente, con autenticación de usuarios, tablero Kanban y panel administrativo.

---

## ✨ Funcionalidades

- **Autenticación**: Registro, login y logout de usuarios
- **Proyectos**: Crear, editar, eliminar y buscar proyectos con filtros por estado
- **Tareas**: Tablero Kanban con columnas Por Hacer / En Progreso / Completadas
- **Progreso**: Barra de progreso automática por proyecto
- **Seguridad**: Protección CSRF, LoginRequiredMixin, acceso solo a recursos propios
- **Admin**: Panel administrativo personalizado con inline de tareas
- **Tests**: Suite de pruebas unitarias para modelos y vistas

---

## 🗂️ Estructura del Proyecto

```
taskflow/
├── taskflow/              # Configuración principal
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── accounts/              # App de usuarios
│   ├── models.py          # UserProfile
│   ├── views.py           # Register, Login, Logout, Profile
│   ├── forms.py           # RegisterForm, LoginForm
│   ├── urls.py
│   └── admin.py
├── projects/              # App de proyectos y tareas
│   ├── models.py          # Project, Task
│   ├── views.py           # CRUD Proyectos y Tareas
│   ├── forms.py           # ProjectForm, TaskForm
│   ├── urls.py
│   └── admin.py
├── templates/             # Plantillas HTML
│   ├── base.html          # Template base con herencia
│   ├── accounts/
│   │   ├── login.html
│   │   └── register.html
│   └── projects/
│       ├── list.html
│       ├── detail.html    # Tablero Kanban
│       ├── form.html
│       └── confirm_delete.html
├── tests/
│   └── test_all.py        # Pruebas unitarias
├── manage.py
├── requirements.txt
└── README.md
```

---

## 🚀 Instalación y Uso

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/taskflow.git
cd taskflow
```

### 2. Crear entorno virtual

```bash
python -m venv venv

# En Linux/Mac:
source venv/bin/activate

# En Windows:
venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Aplicar migraciones

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Crear superusuario (para el admin)

```bash
python manage.py createsuperuser
```

### 6. Iniciar el servidor

```bash
python manage.py runserver
```

### 7. Abrir en el navegador

| URL | Descripción |
|---|---|
| `http://127.0.0.1:8000/` | Inicio (redirige a proyectos) |
| `http://127.0.0.1:8000/accounts/login/` | Iniciar sesión |
| `http://127.0.0.1:8000/accounts/register/` | Registrarse |
| `http://127.0.0.1:8000/projects/` | Lista de proyectos |
| `http://127.0.0.1:8000/admin/` | Panel administrativo |

---

## 🧪 Ejecutar Pruebas

```bash
python manage.py test tests
```

Para ver el detalle de cada prueba:

```bash
python manage.py test tests --verbosity=2
```

### Cobertura de pruebas

| Área | Pruebas incluidas |
|---|---|
| `ProjectModelTest` | str, progreso, conteos, estado por defecto, relaciones |
| `TaskModelTest` | str, prioridad, estado, relación, cascade delete |
| `AuthViewsTest` | login correcto/incorrecto, registro |
| `ProjectViewsTest` | autenticación, CRUD, búsqueda, toggle tareas |

---

## 🔐 Seguridad implementada

- **CSRF**: Todos los formularios incluyen `{% csrf_token %}`
- **LoginRequiredMixin**: Todas las vistas de proyectos requieren autenticación
- **Filtro por propietario**: Los usuarios solo acceden a sus propios proyectos y tareas
- **Validaciones**: Validación de datos en formularios antes de guardar en BD
- **Redireccionamiento seguro**: `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL` configurados

---

## 🛠️ Stack Tecnológico

- **Backend**: Django 5.x
- **Base de datos**: SQLite (desarrollo)
- **Frontend**: HTML5 + CSS3 + JavaScript vanilla
- **Fuentes**: Google Fonts (Syne + DM Sans)

---

## 📌 Modelos

### `Project`
| Campo | Tipo | Descripción |
|---|---|---|
| `name` | CharField | Nombre del proyecto |
| `description` | TextField | Descripción opcional |
| `owner` | ForeignKey(User) | Propietario |
| `status` | CharField | active / completed / paused |
| `deadline` | DateField | Fecha límite opcional |

### `Task`
| Campo | Tipo | Descripción |
|---|---|---|
| `title` | CharField | Título de la tarea |
| `project` | ForeignKey(Project) | Proyecto al que pertenece |
| `assigned_to` | ForeignKey(User) | Usuario asignado (opcional) |
| `priority` | CharField | low / medium / high |
| `status` | CharField | todo / in_progress / done |
| `due_date` | DateField | Fecha límite opcional |

---

## 👤 Autor

Desarrollado como proyecto de evaluación del módulo Django Web App.
