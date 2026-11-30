from django.shortcuts import render

# Create your views here.
from django.shortcuts import render,redirect,get_object_or_404
from .models import User,Post,Like,Comment,Follow

# Create your views here.
def register(request):
    if request.method == 'POST':
        fullname = request.POST.get('fullname')
        username = request.POST.get('username')
        password = request.POST.get('password')
        bio = request.POST.get('bio','')
        profile_pic = request.FILES.get('profile_pic')

        u=User()
        u.fullname = fullname
        u.username = username
        u.password = password
        u.bio = bio
        u.profile_pic = profile_pic
        u.save()
        return redirect('login')
    return render(request,'register.html')


def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        u=User.objects.filter(username=username,password=password).first()
        if u:
            request.session['user_id'] = u.id
            return redirect('/profile')
    return render(request,'login.html')


def home(request):
    posts=Post.objects.filter(post_active=True).order_by('-post_id')
    return render(request,'home.html',{'posts':posts})


def profile(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('/login')
    userobj=get_object_or_404(User,id=user_id)
    posts=Post.objects.filter(post_user=userobj).order_by('-post_id')
    followers_count=Follow.objects.filter(follow_target=userobj).count()
    following_count=Follow.objects.filter(follow_user=userobj).count()
    return render(request,'profile.html',{
        'user':userobj,
        'posts':posts,
        'followers_count':followers_count,
        'following_count':following_count,
    })


def logout(request):
    request.session.flush()
    return redirect('/')


def create_post(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('/login')
    userobj=get_object_or_404(User,id=user_id)
    if request.method == 'POST':
        caption = request.POST.get('caption','')
        post_file = request.FILES.get('post_file')

        p=Post()
        p.post_user=userobj
        p.post_caption=caption
        p.post_file=post_file
        p.save()
        return redirect('home')
    return render(request,'create_post.html')


def like_post(request,post_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('/login')
    userobj=get_object_or_404(User,id=user_id)
    post=get_object_or_404(Post,post_id=post_id)
    existing=Like.objects.filter(like_user=userobj,like_post=post).first()
    if existing:
        existing.delete()
    else:
        l=Like()
        l.like_user=userobj
        l.like_post=post
        l.save()
    return redirect('home')


def add_comment(request,post_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('/login')
    userobj=get_object_or_404(User,id=user_id)
    post=get_object_or_404(Post,post_id=post_id)
    if request.method == 'POST':
        text = request.POST.get('comment_text')
        c=Comment()
        c.comment_user=userobj
        c.comment_post=post
        c.comment_text=text
        c.save()
    return redirect('home')


def follow_user(request,user_id):
    current_id = request.session.get('user_id')
    if not current_id:
        return redirect('/login')
    userobj=get_object_or_404(User,id=current_id)
    target=get_object_or_404(User,id=user_id)
    if target != userobj:
        existing=Follow.objects.filter(follow_user=userobj,follow_target=target).first()
        if existing:
            existing.delete()
        else:
            f=Follow()
            f.follow_user=userobj
            f.follow_target=target
            f.save()
    return redirect('home')