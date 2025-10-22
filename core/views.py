from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from .models import FileUpload, UserQuota, FileLog

def login_view(request):
    if request.method == 'POST':
        user = authenticate(request, username=request.POST['username'], password=request.POST['password'])
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid credentials')
    return render(request, 'auth/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken. Please choose another.')
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password)
        UserQuota.objects.create(user=user)
        messages.success(request, 'Account created. Please log in.')
        return redirect('login')

    return render(request, 'auth/register.html')


@login_required
def dashboard(request):
    files = FileUpload.objects.filter(user=request.user)
    quota = UserQuota.objects.get(user=request.user)
    logs = FileLog.objects.filter(user=request.user).order_by('-timestamp')[:10]

    # Calculate percentage used safely
    if quota.max_storage_mb > 0:
        percent_used = (quota.used_storage_mb / quota.max_storage_mb) * 100
    else:
        percent_used = 0

    return render(request, 'dashboard.html', {
        'files': files,
        'quota': quota,
        'logs': logs,
        'percent_used': round(percent_used, 2),
    })


@login_required
def upload_file(request):
    if request.method == 'POST':
        file = request.FILES['file']
        size_mb = file.size / (1024 * 1024)
        quota = UserQuota.objects.get(user=request.user)

        if quota.used_storage_mb + size_mb > quota.max_storage_mb:
            return render(request, 'upload.html', {'error': 'Quota exceeded!'})

        s3_url = f"https://s3.amazonaws.com/yourbucket/{file.name}"

        FileUpload.objects.create(
            user=request.user,
            file_name=file.name,
            file_type=file.content_type,
            file_size_mb=size_mb,
            s3_url=s3_url
        )

        quota.used_storage_mb += size_mb
        quota.save()

        FileLog.objects.create(user=request.user, action='upload', file_name=file.name)

        if quota.used_storage_mb / quota.max_storage_mb > 0.8:
            send_mail('Quota Warning',
                      f'You have used {quota.used_storage_mb:.2f} MB of your {quota.max_storage_mb} MB quota.',
                      settings.DEFAULT_FROM_EMAIL, [request.user.email])

        send_mail('File Uploaded',
                  f'{file.name} uploaded successfully.',
                  settings.DEFAULT_FROM_EMAIL, [request.user.email])

        return redirect('dashboard')
    return render(request, 'upload.html')

@login_required
def delete_file(request, file_id):
    file = FileUpload.objects.get(id=file_id, user=request.user)
    quota = UserQuota.objects.get(user=request.user)
    quota.used_storage_mb -= file.file_size_mb
    quota.save()
    FileLog.objects.create(user=request.user, action='delete', file_name=file.file_name)
    file.delete()
    send_mail('File Deleted', f'{file.file_name} was deleted.', settings.DEFAULT_FROM_EMAIL, [request.user.email])
    return redirect('dashboard')

@login_required
def rename_file(request, file_id):
    file = FileUpload.objects.get(id=file_id, user=request.user)
    if request.method == 'POST':
        new_name = request.POST['new_name']
        file.file_name = new_name
        file.save()
        FileLog.objects.create(user=request.user, action='modify', file_name=new_name)
        return redirect('dashboard')
    return render(request, 'rename.html', {'file': file})

@login_required
def search_files(request):
    query = request.GET.get('q', '')
    file_type = request.GET.get('type', '')
    files = FileUpload.objects.filter(user=request.user)
    if query:
        files = files.filter(file_name__icontains=query)
    if file_type:
        files = files.filter(file_type__icontains=file_type)
    return render(request, 'search.html', {'files': files})