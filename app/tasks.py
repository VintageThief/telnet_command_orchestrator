from celery import Celery
from celery.utils.log import get_task_logger
import os
import asyncio
import sys
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import CommandExecution
from app.telnet_client import execute_telnet_commands

celery = Celery(__name__)
celery.conf.broker_url = os.getenv("REDIS_URL")
celery.conf.result_backend = os.getenv("REDIS_URL")

celery.conf.accept_content = ['json']
celery.conf.task_serializer = 'json'
celery.conf.result_serializer = 'json'

logger = get_task_logger(__name__)


@celery.task(bind=True, max_retries=3, ignore_result=True)
def run_telnet_job(self, execution_id: str, user_id: int, commands: list):
    """
    Синхронная задача, которая запускает асинхронный код
    """

    async def _run():
        try:
            async with AsyncSessionLocal() as db:
                result = await db.execute(
                    select(CommandExecution).where(CommandExecution.execution_id == execution_id)
                )
                execution = result.scalar_one_or_none()
                if not execution:
                    logger.error(f"Execution not found: {execution_id}")
                    return

                execution.status = "Pending"
                await db.commit()

                host = os.getenv("TELNET_HOST", "telnet-test-server")
                port = int(os.getenv("TELNET_PORT", "23"))
                username = os.getenv("TELNET_USERNAME", "testuser")
                password = os.getenv("TELNET_PASSWORD", "testpass")

                logger.info(f"Connecting to {host}:{port} as {username}")
                success, output = await execute_telnet_commands(commands, host, port, username, password)

                execution.result = output
                execution.status = "Success" if success else "Fail"
                await db.commit()

        except Exception as e:
            logger.error(f"Error in telnet job: {e}", exc_info=True)
            try:
                async with AsyncSessionLocal() as db:
                    result = await db.execute(
                        select(CommandExecution).where(CommandExecution.execution_id == execution_id)
                    )
                    execution = result.scalar_one_or_none()
                    if execution:
                        execution.status = "Fail"
                        execution.result = [f"Internal error: {str(e)}"]
                        await db.commit()
            except Exception as inner_e:
                logger.error(f"Error updating failed status: {inner_e}")

    # Создаем новый event loop для каждой задачи
    if sys.platform == 'win32':
        # Для Windows
        loop = asyncio.ProactorEventLoop()
        asyncio.set_event_loop(loop)
    else:
        # Для Linux/Unix
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(_run())
    except Exception as e:
        logger.error(f"Loop error: {e}", exc_info=True)
        self.retry(exc=e, countdown=120)
    finally:
        loop.close()
        asyncio.set_event_loop(None)