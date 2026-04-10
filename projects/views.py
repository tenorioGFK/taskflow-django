from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.db.models import Q
from .models import Project, Task
from .forms import ProjectForm, TaskForm


class ProjectListView(LoginRequiredMixin, ListView):
    """Lista de proyectos del usuario autenticado."""
    model = Project
    template_name = 'projects/list.html'
    context_object_name = 'projects'

    def get_queryset(self):
        qs = Project.objects.filter(owner=self.request.user)
        search = self.request.GET.get('q')
        if search:
            qs = qs.filter(Q(name__icontains=search) | Q(description__icontains=search))
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        projects = context['projects']
        context['total_projects'] = projects.count()
        context['active_projects'] = projects.filter(status='active').count()
        context['completed_projects'] = projects.filter(status='completed').count()
        context['total_tasks'] = Task.objects.filter(project__owner=self.request.user).count()
        context['search_query'] = self.request.GET.get('q', '')
        context['status_filter'] = self.request.GET.get('status', '')
        return context


class ProjectDetailView(LoginRequiredMixin, DetailView):
    """Detalle de un proyecto con sus tareas."""
    model = Project
    template_name = 'projects/detail.html'
    context_object_name = 'project'

    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        project = self.object
        context['tasks_todo'] = project.tasks.filter(status='todo')
        context['tasks_in_progress'] = project.tasks.filter(status='in_progress')
        context['tasks_done'] = project.tasks.filter(status='done')
        context['task_form'] = TaskForm()
        context['progress'] = project.get_progress()
        context['task_counts'] = project.get_task_counts()
        return context


class ProjectCreateView(LoginRequiredMixin, CreateView):
    """Crear un nuevo proyecto."""
    model = Project
    form_class = ProjectForm
    template_name = 'projects/form.html'
    success_url = reverse_lazy('projects:list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, '✅ Proyecto creado exitosamente.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Nuevo Proyecto'
        context['btn_text'] = 'Crear Proyecto'
        return context


class ProjectUpdateView(LoginRequiredMixin, UpdateView):
    """Editar un proyecto existente."""
    model = Project
    form_class = ProjectForm
    template_name = 'projects/form.html'

    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user)

    def get_success_url(self):
        return reverse_lazy('projects:detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, '✅ Proyecto actualizado correctamente.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Proyecto'
        context['btn_text'] = 'Guardar Cambios'
        return context


class ProjectDeleteView(LoginRequiredMixin, DeleteView):
    """Eliminar un proyecto."""
    model = Project
    template_name = 'projects/confirm_delete.html'
    success_url = reverse_lazy('projects:list')

    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, '🗑️ Proyecto eliminado.')
        return super().form_valid(form)


@login_required
def task_create(request, project_pk):
    """Crear una tarea en un proyecto."""
    project = get_object_or_404(Project, pk=project_pk, owner=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.save()
            messages.success(request, f'✅ Tarea "{task.title}" creada.')
            return redirect('projects:detail', pk=project_pk)
    return redirect('projects:detail', pk=project_pk)


@login_required
def task_update(request, pk):
    """Actualizar el estado de una tarea."""
    task = get_object_or_404(Task, pk=pk, project__owner=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Tarea actualizada.')
    return redirect('projects:detail', pk=task.project.pk)


@login_required
def task_delete(request, pk):
    """Eliminar una tarea."""
    task = get_object_or_404(Task, pk=pk, project__owner=request.user)
    project_pk = task.project.pk
    if request.method == 'POST':
        task.delete()
        messages.success(request, '🗑️ Tarea eliminada.')
    return redirect('projects:detail', pk=project_pk)


@login_required
def task_toggle_status(request, pk):
    """Cambiar estado de tarea rápidamente."""
    task = get_object_or_404(Task, pk=pk, project__owner=request.user)
    status_cycle = {'todo': 'in_progress', 'in_progress': 'done', 'done': 'todo'}
    task.status = status_cycle.get(task.status, 'todo')
    task.save()
    return redirect('projects:detail', pk=task.project.pk)
