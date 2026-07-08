import logging
import socket
from io import BytesIO

from asgiref.sync import sync_to_async
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from telegram import Update
from telegram.error import InvalidToken, NetworkError, TimedOut
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from bots.models import BotAccessLog
from bots.services import TelegramTextResultService


class Command(BaseCommand):
    help = "Run the Telegram result lookup bot using polling."

    def add_arguments(self, parser):
        parser.add_argument(
            "--token",
            default="",
            help="Telegram bot token. Defaults to TELEGRAM_BOT_TOKEN from .env.",
        )
        parser.add_argument(
            "--connect-timeout",
            default=20,
            type=float,
            help="Seconds to wait while connecting to Telegram.",
        )
        parser.add_argument(
            "--read-timeout",
            default=30,
            type=float,
            help="Seconds to wait while reading from Telegram.",
        )

    def handle(self, *args, **options):
        token = options["token"] or settings.TELEGRAM_BOT_TOKEN
        if not token:
            raise CommandError("Set TELEGRAM_BOT_TOKEN in backend/.env or pass --token.")

        application = (
            Application.builder()
            .token(token)
            .connect_timeout(options["connect_timeout"])
            .read_timeout(options["read_timeout"])
            .build()
        )
        application.add_handler(CommandHandler("start", self.send_service_reply))
        application.add_handler(CommandHandler("help", self.send_service_reply))
        application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.send_service_reply)
        )
        application.add_handler(MessageHandler(filters.COMMAND, self.send_invalid_command))

        self.stdout.write("Connecting to Telegram...")
        self.stdout.flush()
        self.verify_telegram_connection(timeout=options["connect_timeout"])

        self.stdout.write(self.style.SUCCESS("Telegram connection open. Starting polling..."))
        self.stdout.flush()
        telegram_logger = logging.getLogger("telegram.ext")
        was_disabled = telegram_logger.disabled
        telegram_logger.disabled = True
        try:
            application.run_polling()
        except InvalidToken as error:
            raise CommandError(
                "Telegram rejected the bot token. Check TELEGRAM_BOT_TOKEN in backend/.env."
            ) from error
        except (TimedOut, NetworkError) as error:
            raise CommandError(
                "Could not connect to Telegram. Check your internet connection, VPN/firewall, "
                "or try a longer timeout, for example: "
                "python manage.py run_telegram_bot --connect-timeout 60 --read-timeout 60"
            ) from error
        finally:
            telegram_logger.disabled = was_disabled

    def verify_telegram_connection(self, timeout):
        try:
            with socket.create_connection(("api.telegram.org", 443), timeout=timeout):
                return
        except OSError as error:
            raise CommandError(
                "Could not connect to Telegram. Check your internet connection, VPN/firewall, "
                "or try a longer timeout, for example: "
                "python manage.py run_telegram_bot --connect-timeout 60 --read-timeout 60"
            ) from error

    async def send_service_reply(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.effective_message:
            return

        chat_id = update.effective_chat.id if update.effective_chat else ""
        reply = await sync_to_async(TelegramTextResultService.handle_message)(
            update.effective_message.text,
            chat_id=chat_id,
        )
        if reply.response_type == BotAccessLog.ResponseTypes.PDF and reply.pdf_bytes:
            document = BytesIO(reply.pdf_bytes)
            document.name = reply.filename
            await update.effective_message.reply_document(
                document=document,
                filename=reply.filename,
                caption=reply.text,
            )
            return

        await update.effective_message.reply_text(reply.text)

    async def send_invalid_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await self.send_service_reply(update, context)
