import re
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

def escape_md(text):
    return re.sub(r'([_*\[\]()~`>#+\-=|{}.!])', r'\\\1', str(text or ""))

async def get_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message.text.strip()

    if not msg.lower().startswith("get"):
        return

    try:
        parts = msg.split()
        if len(parts) < 3:
            await update.message.reply_text(
                "❌ Usage:\n`Get {region} {uid}`\n\nExample:\n`Get ind 12022250`",
                parse_mode="MarkdownV2"
            )
            return

        region = parts[1].lower()
        uid = parts[2]
        loading = await update.message.reply_text("🔍 Fetching Account Info...")

        # Fetch FF data
        url = f"https://danger-info-alpha.vercel.app/accinfo?uid={uid}&key=DANGERxINFO"
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, headers=headers)

        if res.status_code != 200:
            return await loading.edit_text(f"❌ API Error: {res.status_code}")

        data = res.json()
        if not data.get("basicInfo"):
            return await loading.edit_text("❌ No user data found.")

        b = data["basicInfo"]
        c = data.get("clanBasicInfo", {})
        cap = data.get("captainBasicInfo", {})
        cr = data.get("creditScoreInfo", {})
        pet = data.get("petInfo", {})
        s = data.get("socialInfo", {})

        text = f"""\
🧑‍💻 *Basic Info*
├─ Name: `{escape_md(b.get("nickname"))}`
├─ UID: `{b.get("accountId")}`
├─ Region: `{b.get("region")}`
├─ Level: `{b.get("level")}`
├─ Likes: `{b.get("liked")}`
├─ EXP: `{b.get("exp")}`
├─ BR Rank: `{b.get("brRank")}`
├─ CS Rank: `{b.get("csRank")}`
├─ Max BR Rank: `{b.get("brMaxRank")}`
├─ Max CS Rank: `{b.get("csMaxRank")}`
├─ Title ID: `{b.get("title")}`
├─ Banner ID: `{b.get("bannerId")}`
├─ HeadPic ID: `{b.get("headPic")}`
└─ Version: `{escape_md(b.get("releaseVersion"))}`

🛡️ *Guild Info*
├─ Name: `{escape_md(c.get("clanName", "None"))}`
├─ ID: `{c.get("clanId")}`
├─ Level: `{c.get("clanLevel")}`
├─ Members: `{c.get("memberNum")}/{c.get("capacity")}`
└─ Captain UID: `{c.get("captainId")}`

👑 *Guild Captain*
├─ Name: `{escape_md(cap.get("nickname", "N/A"))}`
├─ UID: `{cap.get("accountId")}`
├─ Region: `{cap.get("region")}`
├─ Level: `{cap.get("level")}`
├─ Likes: `{cap.get("liked")}`
├─ BR Rank: `{cap.get("brRank")}`
├─ CS Rank: `{cap.get("csRank")}`
├─ BR Points: `{cap.get("brRankingPoints")}`
└─ CS Points: `{cap.get("csRankingPoints")}`

🐾 *Pet Info*
├─ Pet ID: `{pet.get("id")}`
├─ Level: `{pet.get("level")}`
├─ EXP: `{pet.get("exp")}`
├─ Skin ID: `{pet.get("skinId")}`
└─ Skill ID: `{pet.get("selectedSkillId")}`

💯 *Credit Score*
├─ Score: `{cr.get("creditScore")}`
├─ Summary Period: `{cr.get("periodicSummaryStartTime")} to {cr.get("periodicSummaryEndTime")}`
└─ Reward State: `{cr.get("rewardState")}`

📜 *Social*
├─ BR Rank Public: `{s.get("brRankShow")}`
├─ CS Rank Public: `{s.get("csRankShow")}`
└─ Bio: `{escape_md(s.get("signature", "None"))}`
"""

        await loading.edit_text(text, parse_mode="MarkdownV2")

    except Exception as e:
        await update.message.reply_text(f"❌ Error:\n`{escape_md(str(e))}`", parse_mode="MarkdownV2")

def main():
    app = ApplicationBuilder().token("8327189676:AAHnz73pBP5eLehy2gBMiY0ikqw7J8jjy9c88uI").build()
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex(r"(?i)^get"), get_info))
    print("🤖 Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()