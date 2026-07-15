class TestHealth:
    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data


class TestAuth:
    def test_register(self, client):
        response = client.post("/api/v1/auth/register", json={
            "email": "new@example.com",
            "password": "password123",
            "full_name": "New User",
        })
        assert response.status_code == 201
        data = response.json()
        assert "access_token" in data
        assert data["user"]["email"] == "new@example.com"

    def test_login(self, client, test_user):
        response = client.post("/api/v1/auth/login", json={
            "email": "test@example.com",
            "password": "password123",
        })
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_login_invalid(self, client, test_user):
        response = client.post("/api/v1/auth/login", json={
            "email": "test@example.com",
            "password": "wrongpassword",
        })
        assert response.status_code == 401

    def test_get_me(self, client, auth_headers):
        response = client.get("/api/v1/auth/me", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["email"] == "test@example.com"

    def test_unauthorized(self, client):
        response = client.get("/api/v1/auth/me")
        assert response.status_code == 401


class TestOrganizations:
    def test_create_organization(self, client, auth_headers):
        response = client.post("/api/v1/organizations", json={
            "name": "Test Org",
            "description": "A test organization",
        }, headers=auth_headers)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Org"
        assert "slug" in data

    def test_list_organizations(self, client, auth_headers):
        client.post("/api/v1/organizations", json={"name": "Org 1"}, headers=auth_headers)
        response = client.get("/api/v1/organizations", headers=auth_headers)
        assert response.status_code == 200
        assert len(response.json()) >= 1


class TestWorkspaces:
    def test_create_workspace(self, client, auth_headers):
        org = client.post("/api/v1/organizations", json={"name": "Org"}, headers=auth_headers).json()
        response = client.post("/api/v1/workspaces", json={
            "name": "Dev Workspace",
            "organization_id": org["id"],
        }, headers=auth_headers)
        assert response.status_code == 201
        assert response.json()["name"] == "Dev Workspace"


class TestProjects:
    def _setup(self, client, auth_headers):
        org = client.post("/api/v1/organizations", json={"name": "Org"}, headers=auth_headers).json()
        ws = client.post("/api/v1/workspaces", json={
            "name": "WS", "organization_id": org["id"],
        }, headers=auth_headers).json()
        return ws

    def test_create_project(self, client, auth_headers):
        ws = self._setup(client, auth_headers)
        response = client.post("/api/v1/projects", json={
            "name": "My Project",
            "workspace_id": ws["id"],
        }, headers=auth_headers)
        assert response.status_code == 201
        assert response.json()["name"] == "My Project"

    def test_list_projects(self, client, auth_headers):
        ws = self._setup(client, auth_headers)
        client.post("/api/v1/projects", json={
            "name": "Project 1", "workspace_id": ws["id"],
        }, headers=auth_headers)
        response = client.get(f"/api/v1/projects?workspace_id={ws['id']}", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["meta"]["total"] >= 1


class TestTasks:
    def _setup_project(self, client, auth_headers):
        org = client.post("/api/v1/organizations", json={"name": "Org"}, headers=auth_headers).json()
        ws = client.post("/api/v1/workspaces", json={
            "name": "WS", "organization_id": org["id"],
        }, headers=auth_headers).json()
        project = client.post("/api/v1/projects", json={
            "name": "Project", "workspace_id": ws["id"],
        }, headers=auth_headers).json()
        return project

    def test_create_task(self, client, auth_headers):
        project = self._setup_project(client, auth_headers)
        response = client.post("/api/v1/tasks", json={
            "title": "Test Task",
            "project_id": project["id"],
        }, headers=auth_headers)
        assert response.status_code == 201
        assert response.json()["title"] == "Test Task"

    def test_list_tasks(self, client, auth_headers):
        project = self._setup_project(client, auth_headers)
        client.post("/api/v1/tasks", json={
            "title": "Task 1", "project_id": project["id"],
        }, headers=auth_headers)
        response = client.get(f"/api/v1/tasks?project_id={project['id']}", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["meta"]["total"] >= 1


class TestAI:
    def test_chat_sync(self, client, auth_headers):
        response = client.post("/api/v1/ai/chat/sync", json={
            "message": "Hello, how can you help?",
        }, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert "conversation_id" in data

    def test_list_conversations(self, client, auth_headers):
        client.post("/api/v1/ai/chat/sync", json={"message": "Hi"}, headers=auth_headers)
        response = client.get("/api/v1/ai/conversations", headers=auth_headers)
        assert response.status_code == 200
        assert len(response.json()) >= 1


class TestDashboard:
    def test_overview(self, client, auth_headers):
        response = client.get("/api/v1/dashboard/overview", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "projects" in data
        assert "tasks" in data
        assert "ai_usage" in data

    def test_activity(self, client, auth_headers):
        response = client.get("/api/v1/dashboard/activity", headers=auth_headers)
        assert response.status_code == 200
        assert "data" in response.json()
