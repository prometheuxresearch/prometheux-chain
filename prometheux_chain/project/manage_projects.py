"""
Project Management Module

Copyright (C) Prometheux Limited. All rights reserved.

Author: Prometheux Limited
"""

import warnings

from ..client.jarvispy_client import JarvisPyClient


def _check(response, action="operation"):
    """Raise on error, return data on success."""
    if response.get('status') != 'success':
        raise Exception(f"Project {action} failed: {response.get('message', 'Unknown error')}")
    return response.get('data')


def save_project(project_id=None, project_name=None, description=None):
    """Save or create a project."""
    data = _check(JarvisPyClient.save_project(
        project_id=project_id, project_name=project_name, description=description), "save")
    # The save endpoint returns the (server-generated on create) id under
    # 'project_id', not 'id'.
    if isinstance(data, dict):
        return data.get('project_id')
    return data


def list_projects():
    """List all projects."""
    return _check(JarvisPyClient.list_projects(), "list")


def load_project(project_id):
    """Load a project by ID."""
    return _check(JarvisPyClient.load_project(project_id=project_id), "load")


def cleanup_projects(project_id=None):
    """Delete a project and its resources."""
    response = JarvisPyClient.cleanup_projects(project_id=project_id)
    if response.get('status') != 'success':
        raise Exception(f"Project cleanup failed: {response.get('message', 'Unknown error')}")


def copy_project(project_id, new_project_name=None, compute=None):
    """Copy a project."""
    return _check(JarvisPyClient.copy_project(
        project_id=project_id, new_project_name=new_project_name, compute=compute), "copy")


def archive_project(project_id):
    """Archive a project: it is treated as deleted until unarchived, and nothing in it is lost.

    An owner's archive applies to everyone the project is shared with; a
    collaborator's applies to them alone. Returns the archive state.
    """
    return _check(JarvisPyClient.archive_project(project_id=project_id), "archive")


def unarchive_project(project_id):
    """Bring an archived project back as it was. Returns the archive state."""
    return _check(JarvisPyClient.unarchive_project(project_id=project_id), "unarchive")


def export_tree(project_id, slug=None):
    """Export a project as a file tree: ``{"ontology", "files", "warnings"}``.

    ``files`` is a list of ``{"path", "content"}`` — the same tree the app's
    Export downloads as a .zip. ``slug`` names the directory under ``ontologies/``.
    """
    return _check(JarvisPyClient.export_tree(project_id=project_id, slug=slug), "export tree")


def export_project(project_id=None):
    """Export a single project."""
    return _check(JarvisPyClient.export_project(project_id=project_id), "export")


_JSON_IMPORT_DEPRECATED = (
    "{name}() is deprecated and will be removed in a future release. Projects now "
    "move as a .zip file tree: export one from the app or with `px pull`, and import "
    "it from the app or with `px apply`."
)


def _warn_deprecated(name):
    warnings.warn(_JSON_IMPORT_DEPRECATED.format(name=name), DeprecationWarning, stacklevel=3)


def import_project(export_data, force_new_id=False, compute=None):
    """Import a project from exported data.

    .. deprecated:: Use a .zip project tree with `px apply` or the app's Import.
    """
    _warn_deprecated("import_project")
    if not export_data or not isinstance(export_data, dict):
        raise ValueError("export_data must be a non-empty dictionary")
    return _check(JarvisPyClient.import_project(
        export_data=export_data, force_new_id=force_new_id, compute=compute), "import")


def export_workspace():
    """Export the entire workspace.

    .. deprecated:: Use `px pull` for each project.
    """
    _warn_deprecated("export_workspace")
    return _check(JarvisPyClient.export_workspace(), "workspace export")


def import_workspace(export_data):
    """Import an entire workspace from exported data.

    .. deprecated:: Use `px apply` on a pulled workspace.
    """
    _warn_deprecated("import_workspace")
    if not export_data or not isinstance(export_data, dict):
        raise ValueError("export_data must be a non-empty dictionary")
    return _check(JarvisPyClient.import_workspace(export_data=export_data), "workspace import")


# ── Templates ─────────────────────────────────────────────────────────────

def list_templates():
    """List the available project templates from the marketplace."""
    return _check(JarvisPyClient.list_templates(), "list templates")


def import_template(template_id, new_project_name=None, compute=None):
    """Create a new project from a marketplace template."""
    return _check(JarvisPyClient.import_template(
        template_id=template_id, new_project_name=new_project_name, compute=compute), "import template")


def create_project_from_context(context, concept_names=None, file_paths=None):
    """Create a project from free-text context and optional file attachments.

    ``file_paths`` is a list of local file paths to upload alongside the context.
    """
    return _check(JarvisPyClient.create_project_from_context(
        context=context, concept_names=concept_names, file_paths=file_paths), "create from context")


# ── Snapshots (versioning) ─────────────────────────────────────────────────

def create_snapshot(project_id, description=None):
    """Create a point-in-time snapshot of a project."""
    return _check(JarvisPyClient.create_snapshot(
        project_id=project_id, description=description), "create snapshot")


def list_snapshots(project_id):
    """List all snapshots for a project (metadata only)."""
    return _check(JarvisPyClient.list_snapshots(project_id=project_id), "list snapshots")


def restore_snapshot(snapshot_id, project_id, create_safety_snapshot=True):
    """Restore a project from a previously saved snapshot."""
    return _check(JarvisPyClient.restore_snapshot(
        snapshot_id=snapshot_id, project_id=project_id,
        create_safety_snapshot=create_safety_snapshot), "restore snapshot")


def delete_snapshot(snapshot_id, project_id):
    """Delete a single snapshot."""
    response = JarvisPyClient.delete_snapshot(snapshot_id=snapshot_id, project_id=project_id)
    if response.get('status') != 'success':
        raise Exception(f"Project delete snapshot failed: {response.get('message', 'Unknown error')}")
