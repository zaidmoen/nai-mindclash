"""Fail closed if a preview connection has unexpected role/schema privileges."""
from django.core.exceptions import ImproperlyConfigured


def verify_preview_connection(sender, connection, **kwargs):
    if connection.alias != "default":
        return
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT current_user, current_schema(),
                   has_schema_privilege(current_user, 'mindclash', 'USAGE'),
                   has_schema_privilege(current_user, 'mindclash', 'CREATE')
        """)
        role, schema, can_read, can_create = cursor.fetchone()
    if role != "mindclash_preview_app" or schema != "mindclash_preview" or can_read or can_create:
        connection.close()
        raise ImproperlyConfigured("Preview database isolation check failed.")
