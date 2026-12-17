from django.db import migrations


def select_initial_video(apps, schema_editor):
    Video = apps.get_model("cms", "Video")
    first_video = Video.objects.order_by("sort_order", "pk").first()
    if first_video and not Video.objects.filter(featured=True).exists():
        first_video.featured = True
        first_video.save(update_fields=("featured",))


class Migration(migrations.Migration):
    dependencies = [("cms", "0003_video_featured_video_cms_single_featured_video")]
    operations = [migrations.RunPython(select_initial_video, migrations.RunPython.noop)]
