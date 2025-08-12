from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile

# 1) Create profile when a new user is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

# 2) Ensure the profile is saved when user is saved
@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    # created profiles might already exist; this also ensures a related profile is saved
    try:
        instance.profile.save()
    except Profile.DoesNotExist:
        # If for some reason profile doesn't exist, create it
        Profile.objects.create(user=instance)

# 3) Delete avatar file when Profile is deleted
@receiver(post_delete, sender=Profile)
def delete_avatar_on_profile_delete(sender, instance, **kwargs):
    # `instance.avatar.delete(save=False)` uses Django Storage API and is safe for various storages
    if instance.avatar:
        try:
            instance.avatar.delete(save=False)
        except Exception:
            pass

# Optional: delete old avatar file when replacing with a new one on update
@receiver(pre_save, sender=Profile)
def delete_old_avatar_on_change(sender, instance, **kwargs):
    if not instance.pk:
        return False  # new profile, nothing to delete
    try:
        old = Profile.objects.get(pk=instance.pk)
    except Profile.DoesNotExist:
        return False

    old_file = old.avatar
    new_file = instance.avatar
    if old_file and old_file != new_file:
        try:
            old_file.delete(save=False)
        except Exception:
            pass