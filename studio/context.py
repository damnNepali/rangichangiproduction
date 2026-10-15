from django.conf import settings


def studio(request):
    return {"studio": settings.STUDIO}
