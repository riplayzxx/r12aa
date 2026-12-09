
import discord
import asyncio

from discord import app_commands
from discord.ext import commands
from mcrcon import MCRcon

# ==========================================
# CONFIGURATION
# ==========================================

TOKEN = "MTU4MDI3ODkzMzg4MDg0MDI4NA.GYwHmO.JvCtF2d1oCS4iV4G4jk75_P1s7XXHOyu21M7mA"

RCON_HOST = "213.170.135.181:25578"
RCON_PORT = 25575
RCON_PASSWORD = "orangeJuice"

GUILD_ID = 1566359498132819968

ADMIN_IDS = {
    1286819528805843020
}

# ==========================================
# BOT SETUP
# ==========================================

intents = discord.Intents.default()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

# ==========================================
# RCON SYSTEM
# ==========================================

def run_rcon(command):
    with MCRcon(
        RCON_HOST,
        RCON_PASSWORD,
        port=RCON_PORT
    ) as client:
        return client.command(command)


async def execute(command):
    return await asyncio.to_thread(run_rcon, command)


# ==========================================
# PERMISSIONS
# ==========================================

async def admin_check(interaction: discord.Interaction):
    return interaction.user.id in ADMIN_IDS


async def admin_command(interaction, command):
    await interaction.response.defer(ephemeral=True)

    try:
        result = await execute(command)

        if not result:
            result = "Command executed successfully."

        await interaction.followup.send(
            f"```text\n{result[:1800]}\n```",
            ephemeral=True
        )

    except Exception as error:
        await interaction.followup.send(
            f"RCON Error: {error}",
            ephemeral=True
        )


# ==========================================
# PUBLIC COMMANDS
# ==========================================

@bot.tree.command(name="server", description="Check Minecraft server status")
async def server(interaction: discord.Interaction):
    await interaction.response.defer()

    try:
        result = await execute("list")

        embed = discord.Embed(
            title="Minecraft Server",
            description=f"```text\n{result}\n```",
            color=discord.Color.green()
        )

        embed.add_field(name="Status", value="Online")

        await interaction.followup.send(embed=embed)

    except Exception:
        await interaction.followup.send(
            "Server is offline or RCON is unreachable."
        )


@bot.tree.command(name="players", description="Show online players")
async def players(interaction: discord.Interaction):
    await interaction.response.defer()

    try:
        result = await execute("list")

        await interaction.followup.send(
            f"**Online Players**\n```text\n{result}\n```"
        )

    except Exception as error:
        await interaction.followup.send(f"Error: {error}")


# ==========================================
# ADMIN COMMANDS
# ==========================================

@bot.tree.command(name="say", description="Send a message to Minecraft")
@app_commands.check(admin_check)
async def say(interaction: discord.Interaction, message: str):
    await admin_command(interaction, f"say {message}")


@bot.tree.command(name="broadcast", description="Broadcast a server announcement")
@app_commands.check(admin_check)
async def broadcast(interaction: discord.Interaction, message: str):
    await admin_command(interaction, f"tellraw @a {{\"text\":{__import__('json').dumps(message)},\"color\":\"gold\"}}")


@bot.tree.command(name="kick", description="Kick a player")
@app_commands.check(admin_check)
async def kick(
    interaction: discord.Interaction,
    player: str,
    reason: str = "Kicked by staff"
):
    await admin_command(interaction, f"kick {player} {reason}")


@bot.tree.command(name="ban", description="Ban a player")
@app_commands.check(admin_check)
async def ban(
    interaction: discord.Interaction,
    player: str,
    reason: str = "Banned by staff"
):
    await admin_command(interaction, f"ban {player} {reason}")


@bot.tree.command(name="unban", description="Unban a player")
@app_commands.check(admin_check)
async def unban(interaction: discord.Interaction, player: str):
    await admin_command(interaction, f"pardon {player}")


@bot.tree.command(name="op", description="Give a player operator")
@app_commands.check(admin_check)
async def op(interaction: discord.Interaction, player: str):
    await admin_command(interaction, f"op {player}")


@bot.tree.command(name="deop", description="Remove operator")
@app_commands.check(admin_check)
async def deop(interaction: discord.Interaction, player: str):
    await admin_command(interaction, f"deop {player}")


@bot.tree.command(name="whitelist", description="Manage the whitelist")
@app_commands.check(admin_check)
@app_commands.choices(action=[
    app_commands.Choice(name="Add", value="add"),
    app_commands.Choice(name="Remove", value="remove")
])
async def whitelist(
    interaction: discord.Interaction,
    action: app_commands.Choice[str],
    player: str
):
    await admin_command(
        interaction,
        f"whitelist {action.value} {player}"
    )


@bot.tree.command(name="gamemode", description="Change a player's gamemode")
@app_commands.check(admin_check)
@app_commands.choices(mode=[
    app_commands.Choice(name="Survival", value="survival"),
    app_commands.Choice(name="Creative", value="creative"),
    app_commands.Choice(name="Adventure", value="adventure"),
    app_commands.Choice(name="Spectator", value="spectator")
])
async def gamemode(
    interaction: discord.Interaction,
    player: str,
    mode: app_commands.Choice[str]
):
    await admin_command(
        interaction,
        f"gamemode {mode.value} {player}"
    )


@bot.tree.command(name="tps", description="Check server TPS")
@app_commands.check(admin_check)
async def tps(interaction: discord.Interaction):
    await admin_command(interaction, "tps")


@bot.tree.command(name="console", description="Execute a console command")
@app_commands.check(admin_check)
async def console(
    interaction: discord.Interaction,
    command: str
):
    await admin_command(interaction, command.lstrip("/"))


# ==========================================
# ERROR HANDLING
# ==========================================

@bot.tree.error
async def on_app_command_error(
    interaction: discord.Interaction,
    error: app_commands.AppCommandError
):
    if isinstance(error, app_commands.CheckFailure):
        message = "You don't have permission to use this command."
    else:
        message = f"An error occurred: {error}"

    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(
            message,
            ephemeral=True
        )


# ==========================================
# STARTUP
# ==========================================

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

    guild = discord.Object(id=GUILD_ID)

    bot.tree.copy_global_to(guild=guild)
    await bot.tree.sync(guild=guild)

    print("Discord slash commands synchronized!")
    print("Riplayz Minecraft Manager is running!")


bot.run(TOKEN)
