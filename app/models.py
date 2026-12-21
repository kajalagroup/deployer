from django.db import models
from rest_framework_api_key.models import APIKey
from django.utils.timezone import now
from django.utils.translation import gettext_lazy as _
import uuid
from django.core.exceptions import ValidationError
import os
import shlex

class Project(models.Model):
    name = models.CharField(verbose_name=_("name"), max_length=128)
    script_path = models.CharField(verbose_name=_("script path"), max_length=256)
    success_text = models.CharField(verbose_name=_("success text"), max_length=256, default="")
    active = models.BooleanField(verbose_name=_("active"), default=True)
    created = models.DateTimeField(
        verbose_name=_("created"),
        default=now,
        db_index=True,
        editable=False,
        blank=True,
    )

    def validate_script_path(self):
        script_file = self.script_path.split(" ")[0]
        if "/" in script_file and not os.path.isfile(script_file):
            raise ValidationError({'script_path': _("{} does not exist").format(script_file)})
    
    @property
    def script_params(self) -> list:
        """
        Extract the script parameters from the script path as shell format
        Sample input: "/some/bash/file/script  'your name' 'my name'"
        Output: ['/some/bash/file/script', 'your name', 'my name']
        Returns:
            list: _description_
        """
        return shlex.split(self.script_path)

    def clean(self):
        self.validate_script_path()

    def __str__(self):
        return self.name


class ProjectAPIKey(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="api_keys",
    )
    apikey = models.OneToOneField(
        APIKey,
        on_delete=models.CASCADE,
        related_name="api_keys",
    )
    created = models.DateTimeField(
        verbose_name=_("created"),
        default=now,
        db_index=True,
        editable=False,
        blank=True,
    )

class MyUUIDField(models.UUIDField):
    def __init__(self, *args, **kwargs):
        kwargs['max_length'] = 36  # newer django drop from 36 to 32
        super(models.UUIDField, self).__init__(*args, **kwargs)

class LogResult(models.Model):
    status_code = models.IntegerField(verbose_name=_("status code"))
    content = models.TextField(verbose_name=_("content"))
    created = models.DateTimeField(
        verbose_name=_("created"),
        default=now,
        db_index=True,
        editable=False,
        blank=True,
    )
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="logresult_set",
    )
    view_token = MyUUIDField(verbose_name=_("view token"), default=uuid.uuid4, editable=False, blank=True, null=True)

    def __str__(self):
        return str(self.created)


class MaintenanceTime(models.Model):
    name = models.CharField(verbose_name=_("name"), max_length=128)
    start_time = models.TimeField()
    end_time = models.TimeField()
    created = models.DateTimeField(
        verbose_name=_("created"),
        default=now,
        db_index=True,
        editable=False,
        blank=True,
    )
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="maintenancetime_set",
    )

    def __str__(self):
        return self.name
