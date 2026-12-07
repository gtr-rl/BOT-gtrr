import discord
from discord import app_commands
from discord.ext import commands
import datetime
import asyncio

CHANNEL_LOGS = "📩・ticket-logs"

class TicketSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(
                label="Compras & Doações",
                description="Ativação VIP, moedas, pacotes e comprovativos",
                emoji="🛒",
                value="compras"
            ),
            discord.SelectOption(
                label="Suporte Técnico",
                description="Ajuda com comandos, bots e problemas no servidor",
                emoji="🛠️",
                value="suporte"
            ),
            discord.SelectOption(
                label="Denúncias & Infrações",
                description="Reportar comportamento tóxico ou infrações",
                emoji="🚨",
                value="denuncias"
            ),
            discord.SelectOption(
                label="Parcerias & Eventos",
                description="Propostas de colaboração e campeonatos",
                emoji="🤝",
                value="parcerias"
            ),
            discord.SelectOption(
                label="Dúvidas & Outros",
                description="Qualquer outro assunto geral",
                emoji="❓",
                value="duvidas"
            )
        ]
        super().__init__(placeholder="Seleciona o motivo do teu atendimento...", min_values=1, max_values=1, options=options, custom_id="ticket_select_menu")

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        guild = interaction.guild
        user = interaction.user

        category_map = {
            "compras": ("🛒-compras", discord.Color.green()),
            "suporte": ("🛠️-suporte", discord.Color.blue()),
            "denuncias": ("🚨-denuncias", discord.Color.red()),
            "parcerias": ("🤝-parcerias", discord.Color.gold()),
            "duvidas": ("❓-duvidas", discord.Color.purple())
        }

        prefix, color = category_map.get(self.values[0], ("🎫-ticket", discord.Color.default()))
        channel_name = f"{prefix}-{user.name.lower()}"

        existing_channel = discord.utils.get(guild.text_channels, name=channel_name)
        if existing_channel:
            await interaction.followup.send(f"⚠️ Já tens um ticket aberto neste departamento: {existing_channel.mention}", ephemeral=True)
            return

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True)
        }

        ticket_category = discord.utils.get(guild.categories, name="TICKETS") or discord.utils.get(guild.categories, name="🎫 TICKETS")

        try:
            ticket_channel = await guild.create_text_channel(
                name=channel_name,
                category=ticket_category,
                overwrites=overwrites,
                topic=f"Ticket de atendimento de {user.name} | Categoria: {self.values[0]} | ID: {user.id}"
            )
        except Exception as e:
            await interaction.followup.send(f"❌ Erro ao criar o canal de ticket: {str(e)}", ephemeral=True)
            return

        embed = discord.Embed(
            title=f"🎫 ATENDIMENTO PRIVADO • {user.name.upper()}",
            description=(
                f"Olá {user.mention}!\n\n"
                f"Obrigado por entrares em contacto com a nossa Central de Atendimento da **GTR e-Sports**.\n\n"
                f"📌 **Categoria selecionada:** `{self.values[0].capitalize()}`\n"
                f"Por favor, descreve detalhadamente o teu problema ou questão e aguarda que um membro da Staff responda.\n\n"
                f"Utiliza o botão abaixo quando quiseres encerrar este atendimento."
            ),
            color=color
        )
        embed.set_footer(text="GTR e-Sports • Atendimento Seguro & Confidencial")

        view = TicketControlView()
        await ticket_channel.send(content=f"{user.mention} @here", embed=embed, view=view)
        await interaction.followup.send(f"✅ O teu ticket foi aberto com sucesso em {ticket_channel.mention}!", ephemeral=True)


class TicketControlView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Fechar Ticket", style=discord.ButtonStyle.danger, emoji="🔒", custom_id="btn_close_ticket")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Verificar permissão ou permitir fechar
        guild = interaction.guild
        channel = interaction.channel

        await interaction.response.send_message("🔒 Este ticket será encerrado e registado nos logs em 5 segundos...", ephemeral=False)
        
        # Enviar Log para o canal 📩・ticket-logs
        logs_channel = discord.utils.get(guild.text_channels, name=CHANNEL_LOGS)
        if not logs_channel:
            for ch in guild.text_channels:
                if "ticket-log" in ch.name or "logs" in ch.name:
                    logs_channel = ch
                    break

        if logs_channel:
            log_embed = discord.Embed(
                title="🔒 TICKET ENCERRADO • REGISTO DE LOG",
                color=discord.Color.red()
            )
            log_embed.description = (
                f"📂 **Canal Fechado:** `{channel.name}`\n"
                f"👤 **Responsável pelo Fecho:** {interaction.user.mention} (`{interaction.user.name}`)\n"
                f"📅 **Data/Hora:** <t:{int(datetime.datetime.now().timestamp())}:F>"
            )
            if channel.topic:
                log_embed.add_field(name="📋 Tópico / Detalhes", value=channel.topic, inline=False)
            
            log_embed.set_footer(text=f"GTR e-Sports • Sistema de Logs • ID do Fecho: {interaction.user.id}")
            await logs_channel.send(embed=log_embed)

        await asyncio.sleep(5)
        try:
            await channel.delete()
        except Exception:
            pass


class TicketPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketSelect())


class TicketsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.bot.add_view(TicketPanelView())
        self.bot.add_view(TicketControlView())

    @app_commands.command(name="painel-tickets", description="Envia o painel oficial da Central de Suporte & Tickets.")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def slash_painel_tickets(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="🎫 CENTRAL DE SUPORTE & TICKETS • GTR E-SPORTS",
            description=(
                "Bem-vindo à nossa **Central Oficial de Atendimento**!\n\n"
                "Se precisas de ajuda, tens alguma dúvida, desejas efetuar uma compra ou reportar uma infração, seleciona a categoria adequada no **menu suspenso abaixo** para abrir um canal de atendimento privado com a nossa Staff.\n\n"
                "──────────────────────────────────────────\n\n"
                "📂 **Categorias Disponíveis:**\n\n"
                "• 🛒 **Compras & Doações:** Ativação VIP, moedas, pacotes e comprovativos\n"
                "• 🛠️ **Suporte Técnico:** Ajuda com comandos, bots e problemas no servidor\n"
                "• 🚨 **Denúncias & Infrações:** Reportar comportamento tóxico ou infrações\n"
                "• 🤝 **Parcerias & Eventos:** Propostas de colaboração e campeonatos\n"
                "• ❓ **Dúvidas & Outros:** Qualquer outro assunto geral\n\n"
                "──────────────────────────────────────────\n\n"
                "⏱️ *O nosso horário de atendimento varia conforme a disponibilidade da Staff.*"
            ),
            color=discord.Color.red()
        )
        if interaction.guild.icon:
            embed.set_thumbnail(url=interaction.guild.icon.url)

        embed.set_footer(text="GTR E-SPORTS • Atendimento Seguro & Confidencial")

        view = TicketPanelView()
        await interaction.channel.send(embed=embed, view=view)
        await interaction.response.send_message("Painel de tickets enviado com sucesso!", ephemeral=True)


async def setup(bot):
    await bot.add_cog(TicketsCog(bot))