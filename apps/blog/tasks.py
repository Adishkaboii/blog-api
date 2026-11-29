from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from apps.blog.models import Comment


@shared_task
def send_new_comment_email(comment_id: int) -> None:
    """Notify the post author about a new comment."""
    comment = Comment.objects.select_related(
        "post__author",
        "author",
    ).get(id=comment_id)

    if comment.author_id == comment.post.author_id:
        return

    send_mail(
        subject=f'New comment on "{comment.post.title}"',
        message=(
            f"{comment.author.first_name} "
            f"{comment.author.last_name}:\n\n"
            f"{comment.body}"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[comment.post.author.email],
    )