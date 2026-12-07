import discord
from discord import app_commands, ui
from discord.ext import commands
from cogs.mans import STATS_DB

def gerar_embed_leaderboard():
    def get_top(modo, limit=3):
        if not STATS_DB:
            return "Nenhum registo ainda."
            
        if modo == "Geral":
            # Ordena todos os jogadores pela soma de (Wins - Losses) de todos os modos
            items = sorted(
                STATS_DB.values(), 
                key=lambda x: (
                    (x["2Mans_wins"] + x["4Mans_wins"] + x["6Mans_wins"]) - 
                    (x["2Mans_losses"] + x["4Mans_losses"] + x["6Mans_losses"])
                ), 
                reverse=True
            )
            lines = []
            for idx, p in enumerate(items[:limit], start=1):
                w = p["2Mans_wins"] + p["4Mans_wins"] + p["6Mans_wins"]
                l = p["2Mans_losses"] + p["4Mans_losses"] + p["6Mans_losses"]
                net = w - l
                if (w + l) > 0:
                    medals = {1: "🥇", 2: "🥈", 3: "🥉"}
                    prefix = medals.get(idx, f"#{idx}")
                    lines.append(f"{prefix} **{p['name']}** — {net} pontos ({w}W / {l}L)")
            return "\n".join(lines) if lines else "Nenhum registo ainda."
        else:
            # Ordena por modo específico (6Mans, 4Mans ou 2Mans) usando Wins - Losses
            items = sorted(
                STATS_DB.values(), 
                key=lambda x: (x[f"{modo}_wins"] - x[f"{modo}_losses"]), 
                reverse=True
            )
            lines = []
            for idx, p in enumerate(items[:limit], start=1):
                w = p[f"{modo}_wins"]
                l = p[f"{modo}_losses"]
                net = w - l
                if (w + l) > 0:
                    lines.append(f"{idx}. **{p['name']}** — {net} pts ({w}W / {l}L)")
            return "\n".join(lines) if lines else "Nenhum registo ainda."

    top_geral = get_top("Geral", limit=5)
    top_6mans = get_top("6Mans", limit=3)
    top_4mans = get_top("4Mans", limit=3)
    top_2mans = get_top("2Mans", limit=3)

    embed = discord.Embed(
        title="🏆 Tabelas Classificativas (Wins - Losses) — GTR E-Sports",
        description=(
            "Acompanha abaixo os melhores jogadores ordenados pelo cálculo **Wins - Losses**.\n"
            "Usa o botão **O Meu Perfil** no painel de fila para consultares as tuas estatísticas.\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "🌐 **LEADERBOARD GERAL (TOP 5)**\n"
            f"{top_geral}\n\n"
            "⚡ **6MANS (TOP 3)**\n"
            f"{top_6mans}\n\n"
            "🔥 **4MANS (TOP 3)**\n"
            f"{top_4mans}\n\n"
            "⚔️ **2MANS (TOP 3)**\n"
            f"{top_2mans}\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        ),
        color=discord.Color.gold()
    )
    embed.set_footer(text="GTR e-Sports • Sincronização por Wins-Losses")
    return embed

class LeaderboardView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Atualizar Tabela", style=discord.ButtonStyle.primary, emoji="🔄", custom_id="btn_refresh_lb")
    async def atualizar_tabela(self, interaction: discord.Interaction, button: ui.Button):
        novo_embed = gerar_embed_leaderboard()
        await interaction.message.edit(embed=novo_embed, view=self)
        await interaction.response.send_message("✅ Tabela atualizada com sucesso!", ephemeral=True)

class LeaderboardCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="leaderboard", description="Envia o painel completo de leaderboards ordenado por Wins-Losses.")
    @app_commands.checks.has_permissions(administrator=True)
    async def leaderboard(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        embed = gerar_embed_leaderboard()
        view = LeaderboardView()
        await interaction.channel.send(embed=embed, view=view)
        await interaction.followup.send("✅ Painel completo de leaderboards enviado com sucesso!", ephemeral=True)

async def setup(bot):
    await bot.add_cog(LeaderboardCog(bot))