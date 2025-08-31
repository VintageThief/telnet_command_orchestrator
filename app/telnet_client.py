import asyncio
import telnetlib3
import logging
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def execute_telnet_commands(commands: list, host: str, port: int, username: str, password: str) -> tuple:
    try:
        reader, writer = await telnetlib3.open_connection(host, port)

        login_prompt = await reader.readuntil(b'login: ')
        logger.info(f"Login prompt: {login_prompt.decode('utf-8')}")

        writer.write(username + '\r\n')

        password_prompt = await reader.readuntil(b'Password: ')
        logger.info(f"Password prompt: {password_prompt.decode('utf-8')}")

        writer.write(password + '\r\n')

        try:
            prompt = await asyncio.wait_for(reader.readuntil(b'$'), timeout=5.0)
            logger.info(f"Prompt detected: {prompt.decode('utf-8')}")
        except asyncio.TimeoutError:
            try:
                prompt = await asyncio.wait_for(reader.readuntil(b'#'), timeout=1.0)
                logger.info(f"Prompt detected: {prompt.decode('utf-8')}")
            except asyncio.TimeoutError:
                try:
                    prompt = await asyncio.wait_for(reader.readuntil(b'>'), timeout=1.0)
                    logger.info(f"Prompt detected: {prompt.decode('utf-8')}")
                except asyncio.TimeoutError:
                    prompt = await reader.read(1024)
                    logger.warning(f"No standard prompt detected, got: {prompt.decode('utf-8', errors='ignore')}")

        prompt_str = prompt.decode('utf-8', errors='ignore') if isinstance(prompt, bytes) else str(prompt)
        if 'Login failed' in prompt_str or 'login incorrect' in prompt_str.lower():
            return False, ['Login failed']

        results = []
        for cmd in commands:
            if not isinstance(cmd, str):
                logger.error(f"Invalid command type: {type(cmd)}, value: {cmd}")
                results.append(f"Invalid command: {cmd}")
                continue

            writer.write(cmd + '\r\n')

            try:
                response = await asyncio.wait_for(reader.readuntil(b'$'), timeout=10.0)

                response_str = response.decode('utf-8', errors='ignore')

                response_str = response_str.replace(cmd, '').strip()

                response_str = re.sub(r'\$\s*$', '', response_str).strip()

                response_str = re.sub(r'\n+', '\n', response_str).strip()

                results.append(response_str)

            except asyncio.TimeoutError:
                results.append(f"Timeout executing command: {cmd}")
            except Exception as e:
                results.append(f"Error executing command {cmd}: {str(e)}")

        writer.close()
        return True, results

    except Exception as e:
        logger.error(f"Telnet error: {e}", exc_info=True)
        return False, [str(e)]