import json, csv
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Project, UploadedImage, Annotation

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def dashboard(request):
    projects = Project.objects.filter(user=request.user)
    if request.method == 'POST':
        project_name = request.POST.get('project_name')
        if project_name:
            Project.objects.create(name=project_name, user=request.user)
            return redirect('dashboard')
    return render(request, 'core/dashboard.html', {'projects': projects})

@login_required
def workspace(request, project_id):
    project = Project.objects.get(id=project_id, user=request.user)
    # Get a list of filenames that have already been saved to the database
    saved_images = list(project.images.values_list('filename', flat=True))
    return render(request, 'core/workspace.html', {
        'project': project, 
        'saved_images_json': json.dumps(saved_images) # Pass it to HTML
    })
@csrf_exempt
@login_required
def save_annotation(request, project_id):
    if request.method == 'POST':
        data = json.loads(request.body)
        project = Project.objects.get(id=project_id, user=request.user)
        
        image, _ = UploadedImage.objects.get_or_create(project=project, filename=data['filename'])
        Annotation.objects.filter(image=image).delete()
        
        for ann in data['annotations']:
            Annotation.objects.create(
                image=image, class_name=ann['class_name'],
                x_min=ann['x'], y_min=ann['y'], width=ann['w'], height=ann['h']
            )
        return JsonResponse({'status': 'success'})

@login_required
def export_csv(request, project_id):
    project = Project.objects.get(id=project_id, user=request.user)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="annotations.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['filename', 'object_count_in_image', 'x_min', 'y_min', 'width', 'height', 'class_id'])
    
    classes = list(Annotation.objects.filter(image__project=project).values_list('class_name', flat=True).distinct())
    class_dict = {name: i for i, name in enumerate(classes)}
    
    for img in project.images.all():
        anns = img.annotations.all()
        for ann in anns:
            writer.writerow([img.filename, anns.count(), ann.x_min, ann.y_min, ann.width, ann.height, class_dict[ann.class_name]])
    return response

@login_required
def export_txt(request, project_id):
    project = Project.objects.get(id=project_id, user=request.user)
    classes = list(Annotation.objects.filter(image__project=project).values_list('class_name', flat=True).distinct())
    
    response = HttpResponse(content_type='text/plain')
    response['Content-Disposition'] = 'attachment; filename="classes.txt"'
    for i, name in enumerate(classes):
        response.write(f"{i}: {name}\n")
    return response
@login_required
def get_annotations(request, project_id):
    project = Project.objects.get(id=project_id, user=request.user)
    filename = request.GET.get('filename')
    try:
        # If the image exists in DB, fetch its annotations
        image = UploadedImage.objects.get(project=project, filename=filename)
        anns = image.annotations.all()
        ann_data = [{'class_name': a.class_name, 'x': a.x_min, 'y': a.y_min, 'w': a.width, 'h': a.height} for a in anns]
        return JsonResponse({'annotations': ann_data})
    except UploadedImage.DoesNotExist:
        # If it hasn't been saved yet, return empty list
        return JsonResponse({'annotations': []})
@login_required
def delete_project(request, project_id):
    if request.method == 'POST':
        # Find the project belonging to this user and delete it
        project = Project.objects.filter(id=project_id, user=request.user).first()
        if project:
            project.delete()
    return redirect('dashboard')