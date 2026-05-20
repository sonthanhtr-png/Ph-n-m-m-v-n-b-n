from pathlib import Path
import sys
import traceback


if __name__ == "__main__":
    log_path = Path("backend.log")
    try:
        log_file = log_path.open("a", encoding="utf-8")
        sys.stdout = log_file
        sys.stderr = log_file
        print("Starting SmartDoc backend...", flush=True)

        import uvicorn

        uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=False, use_colors=False)
        print("SmartDoc backend stopped.", flush=True)
    except Exception:
        log_path.write_text(traceback.format_exc(), encoding="utf-8")
        raise
