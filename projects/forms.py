from django import forms
from .models import Project, Task


class ProjectForm(forms.ModelForm):
    """Formulario para crear y editar proyectos."""
    class Meta:
        model = Project
        fields = ['name', 'description', 'status', 'deadline']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Nombre del proyecto'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe el proyecto...'}),
            'deadline': forms.DateInput(attrs={'type': 'date'}),
            'status': forms.Select(),
        }
        labels = {
            'name': 'Nombre',
            'description': 'Descripción',
            'status': 'Estado',
            'deadline': 'Fecha límite',
        }

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if len(name.strip()) < 3:
            raise forms.ValidationError('El nombre debe tener al menos 3 caracteres.')
        return name.strip()


class TaskForm(forms.ModelForm):
    """Formulario para crear y editar tareas."""
    class Meta:
        model = Task
        fields = ['title', 'description', 'priority', 'status', 'due_date', 'assigned_to']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Título de la tarea'}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Descripción de la tarea...'}),
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'priority': forms.Select(),
            'status': forms.Select(),
            'assigned_to': forms.Select(),
        }
        labels = {
            'title': 'Título',
            'description': 'Descripción',
            'priority': 'Prioridad',
            'status': 'Estado',
            'due_date': 'Fecha límite',
            'assigned_to': 'Asignado a',
        }

    def clean_title(self):
        title = self.cleaned_data.get('title')
        if len(title.strip()) < 3:
            raise forms.ValidationError('El título debe tener al menos 3 caracteres.')
        return title.strip()
