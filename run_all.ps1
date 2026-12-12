$project = $PSScriptRoot

Start-Process powershell -WorkingDirectory $project -ArgumentList "-NoExit", "-Command", ".\.venv\Scripts\Activate.ps1; uvicorn task1_knowledge_brain.app.main:app --reload --port 8000"

Start-Process powershell -WorkingDirectory $project -ArgumentList "-NoExit", "-Command", ".\.venv\Scripts\Activate.ps1; uvicorn task2_inbox_agent.app.main:app --reload --port 8001"

Start-Process powershell -WorkingDirectory $project -ArgumentList "-NoExit", "-Command", ".\.venv\Scripts\Activate.ps1; uvicorn task3_meeting_scope.app.main:app --reload --port 8002"
