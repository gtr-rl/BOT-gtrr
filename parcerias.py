import discord
from discord import app_commands
from discord.ext import commands
import datetime

CHANNEL_PEDIR = "🤝-parcerias-aprovadas-divulgação-pública-automática"
CHANNEL_PRINCIPAL = "🤝・parcerias-discord-principais"

class PartnershipModal(discord.ui.Modal, title="Proposta de Parceria"):
    empresa = discord.ui.TextInput(
        label="Nome da Empresa / Projeto / Equipa",
        placeholder="Ex: Apex Tournaments, Equipa XYZ...",
        required=True
    )
    descricao = discord.ui.TextInput(
        label="Descrição da Parceria",
        placeholder="Descreve a parceria pretendida, proposta e o que tens em mente...",
        style=discord.TextStyle.paragraph,
        required=True
    )
    link = discord.ui.TextInput(
        label="Link (Discord / Website / Redes)",
        placeholder="Ex: https://discord.gg/... ou https://website.com",
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.send_message("✅ A tua proposta de parceria foi enviada com sucesso para a nossa equipa!", ephemeral=True)

        channel = discord.utils.get(interaction.guild.text_channels, name=CHANNEL_PEDIR)
        if not channel:
            for ch in interaction.guild.text_channels:
                if "parceria" in ch.name and ("aprovadas" in ch.name or "divulgação" in ch.name or "automatica" in ch.name or "automática" in ch.name):
                    channel = ch
                    break

        if not channel:
            return

        parceria_id = f"#PART-{interaction.user.id % 1000:03d}"

        embed = discord.Embed(
            title=f"🤝 PROPOSTA DE PARCERIA • {parceria_id}",
            color=discord.Color.gold()
        )
        embed.description = (
            f"**Estado Atual:** 🟡 `PENDENTE DE ANÁLISE`\n"
            f"───────────────────────────────\n\n"
            f"👤 **Candidato / Utilizador**\n"
            f"• **Utilizador:** {interaction.user.mention} (`{interaction.user.name}`)\n"
            f"• **ID:** `{interaction.user.id}`\n\n"
            f"📌 **Nome da Empresa / Projeto / Equipa**\n│ {self.empresa.value}\n\n"
            f"📌 **Descrição da Parceria**\n│ {self.descricao.value}\n\n"
            f"🔗 **Link (Discord / Redes)**\n│ {self.link.value}"
        )

        if interaction.user.display_avatar:
            embed.set_thumbnail(url=interaction.user.display_avatar.url)

        embed.set_footer(
            text=f"Comunidade • Sistema de Parcerias • {parceria_id} • Hoje às {datetime.datetime.now().strftime('%H:%M')}"
        )

        view = ParceriaReviewView(
            candidato_id=interaction.user.id, 
            parc_id_str=parceria_id, 
            empresa_nome=self.empresa.value, 
            descricao_texto=self.descricao.value, 
            link_url=self.link.value,
            candidato_mention=interaction.user.mention,
            candidato_name=interaction.user.name
        )
        await channel.send(embed=embed, view=view)


class ParceriaReviewView(discord.ui.View):
    def __init__(self, candidato_id: int, parc_id_str: str, empresa_nome: str, descricao_texto: str, link_url: str, candidato_mention: str, candidato_name: str):
        super().__init__(timeout=None)
        self.candidato_id = candidato_id
        self.parc_id_str = parc_id_str
        self.empresa_nome = empresa_nome
        self.descricao_texto = descricao_texto
        self.link_url = link_url
        self.candidato_mention = candidato_mention
        self.candidato_name = candidato_name

    @discord.ui.button(label="Aprovar", style=discord.ButtonStyle.green, custom_id="parc_approve_gtr")
    async def btn_approve(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.manage_guild:
            await interaction.response.send_message("Não tens permissão para gerir parcerias.", ephemeral=True)
            return

        embed = interaction.message.embeds[0]
        embed.color = discord.Color.green()
        
        desc_lines = embed.description.split("\n")
        desc_lines[0] = "**Estado Atual:** 🟢 `APROVADA / ACEITE`"
        if "⚖️ **Decisão da Staff**" not in embed.description:
            desc_lines.append(f"\n⚖️ **Decisão da Staff**")
            desc_lines.append(f"• **Responsável:** {interaction.user.mention}")
            desc_lines.append(f"• **Resultado:** Parceria Aceite e Divulgada nos Principais")

        embed.description = "\n".join(desc_lines)
        
        for child in self.children:
            child.disabled = True

        await interaction.message.edit(embed=embed, view=self)

        # Procurar o canal principal de parcerias para onde vai o anúncio final
        target_channel = discord.utils.get(interaction.guild.text_channels, name=CHANNEL_PRINCIPAL)
        if not target_channel:
            for ch in interaction.guild.text_channels:
                if "parceria" in ch.name and ("principal" in ch.name or "principais" in ch.name or "discord-principais" in ch.name):
                    target_channel = ch
                    break

        if target_channel:
            pub_content = f"📢 **NOVA PARCERIA OFICIAL!** 🤝\nConheçam a nossa nova parceria: **{self.empresa_nome}**!\n{self.link_url}"
            
            pub_embed = discord.Embed(
                title=f"🤝 NOVA PARCERIA OFICIAL — {self.empresa_nome.upper()}",
                description=(
                    f"Temos o enorme prazer de apresentar a nossa mais recente parceria oficial com **{self.empresa_nome}**!\n\n"
                    f"──────────────────────────────────────────\n\n"
                    f"📋 **Sobre a Parceria:**\n{self.descricao_texto}\n\n"
                    f"──────────────────────────────────────────\n\n"
                    f"🔗 **Link / Convite Oficial**\n│ 🌐 {self.link_url}\n\n"
                    f"👑 **Representante / Responsável**\n│ {self.candidato_mention} (`{self.candidato_name}`)"
                ),
                color=discord.Color.gold()
            )
            pub_embed.set_footer(text=f"GTR e-Sports • Parcerias Oficiais Estabelecidas • {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}")
            
            if interaction.guild.icon:
                pub_embed.set_thumbnail(url=interaction.guild.icon.url)

            await target_channel.send(content=pub_content, embed=pub_embed)

        await interaction.response.send_message(f"✅ Parceria {self.parc_id_str} **APROVADA** e publicada em `{CHANNEL_PRINCIPAL}`!", ephemeral=True)

    @discord.ui.button(label="Rejeitar", style=discord.ButtonStyle.red, custom_id="parc_reject_gtr")
    async def btn_reject(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.manage_guild:
            await interaction.response.send_message("Não tens permissão para gerir parcerias.", ephemeral=True)
            return

        embed = interaction.message.embeds[0]
        embed.color = discord.Color.red()
        
        desc_lines = embed.description.split("\n")
        desc_lines[0] = "**Estado Atual:** 🔴 `REJEITADA`"
        if "⚖️ **Decisão da Staff**" not in embed.description:
            desc_lines.append(f"\n⚖️ **Decisão da Staff**")
            desc_lines.append(f"• **Responsável:** {interaction.user.mention}")
            desc_lines.append(f"• **Resultado:** Proposta Rejeitada")

        embed.description = "\n".join(desc_lines)
        for child in self.children:
            child.disabled = True

        await interaction.message.edit(embed=embed, view=self)
        await interaction.response.send_message(f"❌ Parceria {self.parc_id_str} marcada como **REJEITADA**.", ephemeral=True)

    @discord.ui.button(label="Em Análise", style=discord.ButtonStyle.secondary, custom_id="parc_analysing_gtr")
    async def btn_analysing(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.manage_guild:
            await interaction.response.send_message("Não tens permissão para gerir parcerias.", ephemeral=True)
            return

        embed = interaction.message.embeds[0]
        embed.color = discord.Color.gold()
        
        desc_lines = embed.description.split("\n")
        desc_lines[0] = f"**Estado Atual:** ⏳ `EM ANÁLISE POR {interaction.user.name.upper()}`"

        embed.description = "\n".join(desc_lines)
        await interaction.message.edit(embed=embed, view=self)
        await interaction.response.send_message(f"⏳ Parceria {self.parc_id_str} marcada em análise por {interaction.user.mention}.", ephemeral=True)


class ParceriaPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Propor Parceria", style=discord.ButtonStyle.blurple, emoji="🤝", custom_id="btn_propor_parceria_gtr_v6")
    async def propor_parceria(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(PartnershipModal())


class ParceriasCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.bot.add_view(ParceriaPanelView())

    @app_commands.command(name="parcerias", description="Envia o painel oficial para propor parcerias.")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def slash_parcerias(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="🤝 PARCERIAS — GTR E-SPORTS",
            description=(
                "Queres propor uma parceria com a **GTR e-Sports**?\n\n"
                "Clica no botão abaixo e preenche o formulário de proposta.\n\n"
                "📋 **Informações necessárias**\n"
                "• Nome da Empresa / Projeto / Equipa\n"
                "• Descrição da Parceria\n"
                "• Link (Discord / Website / Redes)"
            ),
            color=discord.Color.blue()
        )
        if interaction.guild.icon:
            embed.set_thumbnail(url=interaction.guild.icon.url)

        embed.set_footer(text="GTR e-Sports • Parcerias")

        view = ParceriaPanelView()
        await interaction.channel.send(embed=embed, view=view)
        await interaction.response.send_message("Painel de parcerias enviado com sucesso!", ephemeral=True)


async def setup(bot):
    await bot.add_cog(ParceriasCog(bot))