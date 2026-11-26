
import logging

from job_search_agent.core import logging as app_logging


def test_setup_logging_creates_log_file(tmp_path, monkeypatch):
    log_dir = tmp_path / "logs"
    log_file = log_dir / "app.log"

    monkeypatch.setattr(app_logging, "LOG_DIR", log_dir)
    monkeypatch.setattr(app_logging, "LOG_FILE", log_file)

    root_logger = logging.getLogger()
    original_handlers = root_logger.handlers.copy()
    original_level = root_logger.level

    try:
        app_logging.setup_logging()

        logger = logging.getLogger("job_search_agent.test")
        logger.info("Automated logging test")

        for handler in root_logger.handlers:
            handler.flush()

        assert log_file.exists()
        assert "Automated logging test" in log_file.read_text(encoding="utf-8")
    finally:
        for handler in root_logger.handlers[:]:
            handler.close()
            root_logger.removeHandler(handler)

        for handler in original_handlers:
            root_logger.addHandler(handler)

        root_logger.setLevel(original_level)
