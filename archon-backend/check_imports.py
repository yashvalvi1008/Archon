import sys
sys.path.insert(0, '.')
modules = [
    'app.main',
    'app.api.routes.backup_routes',
    'app.api.routes.restore_routes',
    'app.api.routes.verify_routes',
    'app.api.routes.scheduler_routes',
    'app.api.routes.node_routes',
    'app.api.routes.auth_routes',
    'app.api.routes.users_routes',
    'app.api.routes.logs_routes',
]
for m in modules:
    try:
        __import__(m)
        print('OK:', m)
    except Exception as e:
        print('ERROR:', m, '->', type(e).__name__, str(e))
