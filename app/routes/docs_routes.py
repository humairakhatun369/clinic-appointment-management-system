from pathlib import Path
import yaml
from flask import Blueprint, Response, jsonify

docs_bp = Blueprint("docs", __name__)

OPENAPI_PATH = Path(__file__).resolve().parent.parent.parent / "docs" / "openapi.yaml"

SWAGGER_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>CAMS API - Swagger UI (OpenAPI 3.0)</title>
  <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css" />
  <style>
    body { margin: 0; background: #f8fafc; font-family: system-ui, -apple-system, sans-serif; }
    .topbar-custom {
      background: #0f766e; color: #fff; padding: 12px 24px;
      display: flex; justify-content: space-between; align-items: center;
    }
    .topbar-custom a { color: #ccfbf1; text-decoration: none; font-weight: 600; }
  </style>
</head>
<body>
  <div class="topbar-custom">
    <strong>Clinic Appointment Management System (CAMS) &mdash; OpenAPI 3.0 Swagger Docs</strong>
    <a href="/">&larr; Back to Clinic App</a>
  </div>
  <div id="swagger-ui"></div>
  <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
  <script>
    window.onload = function () {
      window.ui = SwaggerUIBundle({
        url: "/api/openapi.json",
        dom_id: "#swagger-ui",
        deepLinking: true,
        persistAuthorization: true
      });
    };
  </script>
</body>
</html>
"""


def load_openapi_spec() -> dict:
    """Load and parse the OpenAPI 3.0 YAML specification."""
    with open(OPENAPI_PATH, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


@docs_bp.get("/api/openapi.json")
def get_openapi_json():
    return jsonify(load_openapi_spec()), 200


@docs_bp.get("/apidocs")
@docs_bp.get("/apidocs/")
def swagger_ui():
    return Response(SWAGGER_HTML, mimetype="text/html")
