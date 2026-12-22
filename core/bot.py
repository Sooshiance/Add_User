import logging
from datetime import datetime, timedelta, timezone
from typing import Any

from telegram import Update
from telegram.constants import ChatMemberStatus
from telegram.error import TelegramError

from telegram.ext import (
    # Application,
    # CommandHandler,
    ContextTypes
)

from config import (
    # BOT_TOKEN,
    CHANNEL_ID,
    INVITE_EXPIRY_HOURS
)

from db import (
    # initialize_database,
    register_user,
    find_user,
    save_invitation
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# --------------------------------
# Register users
# --------------------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:

    user = update.effective_user

    register_user(
        user.id,
        user.username,
        user.first_name
    )

    await update.message.reply_text(
        "سلام!\n"
        "شما در پایگاه داده ربات ثبت شدید.\n\n"
        "از این پس می‌توانید لینک دعوت کانال را از ربات دریافت کنید."
    )


# --------------------------------
# Check channel administrator
# --------------------------------

async def is_channel_admin(update, context) -> bool:

    user_id = update.effective_user.id

    try:

        member = await context.bot.get_chat_member(
            CHANNEL_ID,
            user_id
        )

        return member.status in (
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.OWNER
        )

    except TelegramError:

        return False


# --------------------------------
# Check membership
# --------------------------------

async def is_member(bot, user_id)-> Any | bool:

    try:

        member = await bot.get_chat_member(
            CHANNEL_ID,
            user_id
        )

        return (
            member.status in (
                ChatMemberStatus.MEMBER,
                ChatMemberStatus.ADMINISTRATOR,
                ChatMemberStatus.OWNER
            )
            or (
                member.status == ChatMemberStatus.RESTRICTED
                and member.is_member
            )
        )

    except TelegramError:

        return False


# --------------------------------
# Invite user
# --------------------------------

async def invite(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:

    if not await is_channel_admin(update, context):

        await update.message.reply_text(
            "شما مجوز استفاده از این دستور را ندارید."
        )

        return

    if not context.args:

        await update.message.reply_text(
            "روش استفاده:\n"
            "/invite @username\n\n"
            "یا:\n"
            "/invite 123456789"
        )

        return

    identifier = context.args[0]

    # Find user in database

    user = find_user(identifier)

    if not user:

        await update.message.reply_text(
            "این کاربر در پایگاه داده ربات پیدا نشد.\n"
            "کاربر باید قبلاً ربات را Start کرده باشد."
        )

        return

    user_id, username, first_name = user

    # Check membership

    if await is_member(context.bot, user_id):

        await update.message.reply_text(
            f"{first_name} از قبل عضو کانال است."
        )

        return

    # Create invitation link

    try:

        expiration = datetime.now(timezone.utc) + timedelta(
            hours=INVITE_EXPIRY_HOURS
        )

        invite_link = await context.bot.create_chat_invite_link(
            chat_id=CHANNEL_ID,
            expire_date=expiration,
            member_limit=1
        )

        save_invitation(user_id, invite_link.invite_link)

    except TelegramError as error:

        logging.exception("Invite link creation failed")

        await update.message.reply_text(
            f"ساخت لینک دعوت ناموفق بود:\n{error}"
        )

        return

    # Send link to target user

    user_message_sent = False

    try:

        await context.bot.send_message(
            chat_id=user_id,
            text=(
                f"سلام {first_name}!\n\n"
                "برای عضویت در کانال از لینک زیر استفاده کن:\n\n"
                f"{invite_link.invite_link}\n\n"
                f"این لینک تا {INVITE_EXPIRY_HOURS} ساعت معتبر است."
            )
        )

        user_message_sent = True

    except TelegramError:

        logging.info(
            "Could not send private invitation to user %s",
            user_id
        )

    # Send link to channel admin

    await update.message.reply_text(
        "نتیجه عملیات دعوت:\n\n"
        f"نام: {first_name}\n"
        f"Username: @{username if username else 'ندارد'}\n"
        f"User ID: {user_id}\n\n"
        f"ارسال پیام خصوصی: "
        f"{'موفق' if user_message_sent else 'ناموفق'}\n\n"
        f"لینک عضویت:\n{invite_link.invite_link}"
    )


# --------------------------------
# Check invitation status
# --------------------------------

async def check(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:

    if not await is_channel_admin(update, context):

        await update.message.reply_text("دسترسی غیرمجاز.")

        return

    if not context.args:

        await update.message.reply_text(
            "روش استفاده:\n/check @username"
        )

        return

    user = find_user(context.args[0])

    if not user:

        await update.message.reply_text("کاربر پیدا نشد.")

        return

    user_id, username, first_name = user

    if await is_member(context.bot, user_id):

        await update.message.reply_text(
            f"{first_name} عضو کانال است."
        )

    else:

        await update.message.reply_text(
            f"{first_name} هنوز عضو کانال نیست."
        )
