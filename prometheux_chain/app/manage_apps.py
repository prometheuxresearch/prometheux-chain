"""
App Management Module

CRUD for user-defined apps within a project.

Copyright (C) Prometheux Limited. All rights reserved.

Author: Prometheux Limited
"""

from ..client.jarvispy_client import JarvisPyClient


def _check(response, action="operation"):
    """Raise on error, return data on success."""
    if response.get('status') != 'success':
        raise Exception(f"App {action} failed: {response.get('message', 'Unknown error')}")
    return response.get('data')


def list_all_apps():
    """List metadata for all apps across all projects."""
    return _check(JarvisPyClient.list_all_apps(), "list all")


def list_apps(project_id):
    """List metadata for all apps in a project."""
    return _check(JarvisPyClient.list_apps(project_id=project_id), "list")


def get_app(project_id, app_id):
    """Load a single app with its full definition."""
    return _check(JarvisPyClient.get_app(
        project_id=project_id, app_id=app_id,
    ), "get")


def save_app(project_id, app):
    """Create or update an app. Returns the assigned app id."""
    return _check(JarvisPyClient.save_app(
        project_id=project_id, app=app,
    ), "save")


def delete_app(project_id, app_id):
    """Permanently delete an app."""
    response = JarvisPyClient.delete_app(
        project_id=project_id, app_id=app_id,
    )
    if response.get('status') != 'success':
        raise Exception(f"App delete failed: {response.get('message', 'Unknown error')}")


def publish_app(project_id, app_id):
    """Publish a frozen, shareable snapshot of the app's current draft."""
    return _check(JarvisPyClient.publish_app(
        project_id=project_id, app_id=app_id,
    ), "publish")


def unpublish_app(project_id, app_id):
    """Remove the published snapshot (back to draft-only)."""
    response = JarvisPyClient.unpublish_app(project_id=project_id, app_id=app_id)
    if response.get('status') != 'success':
        raise Exception(f"App unpublish failed: {response.get('message', 'Unknown error')}")
