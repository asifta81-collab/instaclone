from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from .models import User, Post, Like, Comment


def register(request):
    if request.method == 'POST':
        fullname = request.POST.get('fullname')
        username = request.POST.get('username')
        password = request.POST.get('password')
        bio = request.POST.get('bio', '')
        profile_pic = request.FILES.get('profile_pic')

        u = User()
        u.fullname = fullname
        u.username = username
        u.password = password
        u.bio = bio
        u.profile_pic = profile_pic
        u.save()
        return redirect('/login')
    return render(request, 'register.html')


def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        u = User.objects.filter(username=username, password=password).first()
        if u:
            request.session['user_id'] = u.id
            return redirect('/profile')
    return render(request, 'login.html')


def home(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('/login')
    userobj = User.objects.filter(id=user_id).first()
    if not userobj:
        return redirect('/login')
    posts = Post.objects.filter(post_active=True).order_by('-post_id')
    for p in posts:
        p.is_liked = Like.objects.filter(like_user=userobj, like_post=p).exists()
    return render(request, 'home.html', {'posts': posts, 'user': userobj})


def profile(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('/login')
    userobj = User.objects.filter(id=user_id).first()
    if not userobj:
        return redirect('/login')
    posts = Post.objects.filter(post_user=userobj).order_by('-post_id')
    return render(request, 'profile.html', {
        'user': userobj,
        'posts': posts,
    })


def logout(request):
    request.session.flush()
    return redirect('/login')


def create_post(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('/login')
    userobj = User.objects.filter(id=user_id).first()
    if not userobj:
        return redirect('/login')
    if request.method == 'POST':
        caption = request.POST.get('caption', '')
        post_file = request.FILES.get('post_file')

        p = Post()
        p.post_user = userobj
        p.post_caption = caption
        p.post_file = post_file
        p.save()
        return redirect('/')
    return render(request, 'create_post.html')


@require_POST
def delete_post(request, post_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('/login')
    post = Post.objects.filter(post_id=post_id, post_user_id=user_id).first()
    if post:
        post.delete()
    return redirect('/profile')


def like_post(request, post_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('/login')
    userobj = User.objects.filter(id=user_id).first()
    if not userobj:
        return redirect('/login')
    post = Post.objects.filter(post_id=post_id).first()
    if post:
        existing = Like.objects.filter(like_user=userobj, like_post=post)
        if existing.exists():
            existing.delete()
        else:
            l = Like()
            l.like_user = userobj
            l.like_post = post
            l.save()
    return redirect('/')


def add_comment(request, post_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('/login')
    userobj = User.objects.filter(id=user_id).first()
    if not userobj:
        return redirect('/login')
    post = Post.objects.filter(post_id=post_id).first()
    if post and request.method == 'POST':
        text = request.POST.get('comment_text')
        c = Comment()
        c.comment_user = userobj
        c.comment_post = post
        c.comment_text = text
        c.save()
    return redirect('/')