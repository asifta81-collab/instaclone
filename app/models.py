from django.db import models

# Create your models here.
class User(models.Model):
    username=models.CharField(max_length=100)
    password=models.CharField(max_length=100)
    fullname=models.CharField(max_length=100)
    bio=models.CharField(max_length=300,blank=True)
    profile_pic=models.ImageField(upload_to='profiles',blank=True,null=True)
    role=models.CharField(max_length=10,default='user')

    def __str__(self):
        return self.fullname


class Post(models.Model):
    post_id=models.AutoField(primary_key=True)
    post_user=models.ForeignKey(User,on_delete=models.CASCADE)
    post_caption=models.CharField(max_length=400,blank=True)
    post_file=models.FileField(upload_to='posts')
    post_active=models.BooleanField(default=True)

    def __str__(self):
        return self.post_user.fullname+' - '+str(self.post_id)


class Like(models.Model):
    like_id=models.AutoField(primary_key=True)
    like_user=models.ForeignKey(User,on_delete=models.CASCADE)
    like_post=models.ForeignKey(Post,on_delete=models.CASCADE)

    def __str__(self):
        return self.like_user.fullname+' liked '+str(self.like_post.post_id)


class Comment(models.Model):
    comment_id=models.AutoField(primary_key=True)
    comment_user=models.ForeignKey(User,on_delete=models.CASCADE)
    comment_post=models.ForeignKey(Post,on_delete=models.CASCADE)
    comment_text=models.CharField(max_length=400)

    def __str__(self):
        return self.comment_user.fullname+' - '+self.comment_text


class Follow(models.Model):
    follow_id=models.AutoField(primary_key=True)
    follow_user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='following')
    follow_target=models.ForeignKey(User,on_delete=models.CASCADE,related_name='followers')

    def __str__(self):
        return self.follow_user.fullname+' -> '+self.follow_target.fullname