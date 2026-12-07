import discord
from discord.ext import commands
from discord import app_commands

# Modal para renomear a call
class RenomearModal(discord.ui.Modal, title="Renomear Call"):
    novo_nome = discord.ui.TextInput(
        label="Novo nome da call",
        placeholder="Ex: Call do GTR",
        max_length=50
    )

    def __init__(self, channel: discord.VoiceChannel):
        super().__init__()
        self.channel = channel

    async def on_submit(self, interaction: discord.Interaction):
        await self.channel.edit(name=self.novo_nome.value)
        await interaction.response.send_message(f"📝 Call renomeada para **{self.novo_nome.value}** com sucesso!", ephemeral=True)


# Modal para definir o limite de pessoas
class LimiteModal(discord.ui.Modal, title="Limite de Pessoas"):
    limite = discord.ui.TextInput(
        label="Número máximo (0 a 99)",
        placeholder="Ex: 5",
        max_length=2
    )

    def __init__(self, channel: discord.VoiceChannel):
        super().__init__()
        self.channel = channel

    async def on_submit(self, interaction: discord.Interaction):
        try:
            num = int(self.limite.value)
            if 0 <= num <= 99:
                await self.channel.edit(user_limit=num)
                limite_str = "sem limite" if num == 0 else str(num)
                await interaction.response.send_message(f"👥 Limite da call alterado para **{limite_str}** pessoas!", ephemeral=True)
            else:
                await interaction.response.send_message("❌ O número tem de estar entre 0 e 99.", ephemeral=True)
        except ValueError:
            await interaction.response.send_message("❌ Introduz um número válido.", ephemeral=True)


# Select para escolher qual membro expulsar
class ExpulsarSelect(discord.ui.Select):
    def __init__(self, channel: discord.VoiceChannel):
        options = []
        for member in channel.members:
            if member != channel.guild.owner:  # Evita expulsar o dono
                options.append(discord.SelectOption(label=member.display_name, value=str(member.id)))
        
        if not options:
            options.append(discord.SelectOption(label="Nenhum membro na call", value="none"))

        super().__init__(placeholder="Seleciona o membro para expulsar...", min_values=1, max_values=1, options=options)
        self.channel = channel

    async def callback(self, interaction: discord.Interaction):
        if self.values[0] == "none":
            await interaction.response.send_message("❌ Não há membros para expulsar.", ephemeral=True)
            return

        member_id = int(self.values[0])
        member = interaction.guild.get_member(member_id)

        if member and member.voice and member.voice.channel == self.channel:
            await member.move_to(None) # Desconecta o membro da call
            await interaction.response.send_message(f"👞 O membro **{member.display_name}** foi expulso da call!", ephemeral=True)
        else:
            await interaction.response.send_message("❌ O membro já não está na call.", ephemeral=True)


class ExpulsarView(discord.ui.View):
    def __init__(self, channel: discord.VoiceChannel):
        super().__init__(timeout=60)
        self.add_item(ExpulsarSelect(channel))


class PainelCallView(discord.ui.View):
    def __init__(self, owner_id: int):
        super().__init__(timeout=None)
        self.owner_id = owner_id

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("❌ Apenas o dono desta call pode usar estes botões!", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Trancar / Privada", style=discord.ButtonStyle.danger, emoji="🔒")
    async def trancar_call(self, interaction: discord.Interaction, button: discord.ui.Button):
        channel = interaction.user.voice.channel if interaction.user.voice else None
        if channel:
            await channel.set_permissions(interaction.guild.default_role, connect=False)
            await interaction.response.send_message("🔒 Call trancada com sucesso!", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Não estás numa call!", ephemeral=True)

    @discord.ui.button(label="Destrancar / Pública", style=discord.ButtonStyle.success, emoji="🔓")
    async def destrancar_call(self, interaction: discord.Interaction, button: discord.ui.Button):
        channel = interaction.user.voice.channel if interaction.user.voice else None
        if channel:
            await channel.set_permissions(interaction.guild.default_role, connect=True)
            await interaction.response.send_message("🔓 Call destrancada com sucesso!", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Não estás numa call!", ephemeral=True)

    @discord.ui.button(label="Limite de Pessoas", style=discord.ButtonStyle.primary, emoji="👥")
    async def limite_call(self, interaction: discord.Interaction, button: discord.ui.Button):
        channel = interaction.user.voice.channel if interaction.user.voice else None
        if channel:
            await interaction.response.send_modal(LimiteModal(channel))
        else:
            await interaction.response.send_message("❌ Não estás numa call!", ephemeral=True)

    @discord.ui.button(label="Renomear Call", style=discord.ButtonStyle.secondary, emoji="📝")
    async def renomear_call(self, interaction: discord.Interaction, button: discord.ui.Button):
        channel = interaction.user.voice.channel if interaction.user.voice else None
        if channel:
            await interaction.response.send_modal(RenomearModal(channel))
        else:
            await interaction.response.send_message("❌ Não estás numa call!", ephemeral=True)

    @discord.ui.button(label="Expulsar Membro", style=discord.ButtonStyle.danger, emoji="👞")
    async def expulsar_call(self, interaction: discord.Interaction, button: discord.ui.Button):
        channel = interaction.user.voice.channel if interaction.user.voice else None
        if channel:
            if len(channel.members) <= 1:
                await interaction.response.send_message("❌ Não estás acompanhado na call para expulsar alguém.", ephemeral=True)
            else:
                await interaction.response.send_message("👇 Seleciona o membro que pretendes expulsar:", view=ExpulsarView(channel), ephemeral=True)
        else:
            await interaction.response.send_message("❌ Não estás numa call!", ephemeral=True)


class Geral(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.temp_channels = {}

    @app_commands.command(name="criar-call", description="Cria o canal automático de criar calls (Apenas para o Dono)")
    async def criar_call(self, interaction: discord.Interaction):
        if interaction.user != interaction.guild.owner:
            await interaction.response.send_message("❌ Apenas o dono do servidor pode usar este comando!", ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True)

        guild = interaction.guild
        category = interaction.user.voice.channel.category if interaction.user.voice and interaction.user.voice.channel else None
        channel_name = "➕ • criar-call"

        voice_channel = await guild.create_voice_channel(
            name=channel_name,
            category=category
        )

        await interaction.followup.send(f"✅ Canal de criação criado com sucesso: {voice_channel.mention}!", ephemeral=True)

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        if after.channel and after.channel.name == "➕ • criar-call":
            guild = member.guild
            category = after.channel.category
            channel_name = f"🔊 • Call do {member.display_name}"

            overwrites = {
                guild.default_role: discord.PermissionOverwrite(connect=True),
                member: discord.PermissionOverwrite(manage_channels=True, connect=True, move_members=True)
            }

            try:
                voice_channel = await guild.create_voice_channel(
                    name=channel_name,
                    category=category,
                    overwrites=overwrites
                )

                self.temp_channels[voice_channel.id] = member.id
                await member.move_to(voice_channel)

                embed = discord.Embed(
                    title=f".: Painel de Controlo — 🔊 Call do {member.display_name}",
                    description=(
                        f"Olá {member.mention} ({member.name})! O teu canal de voz temporário foi criado com sucesso.\n\n"
                        "🔒 **Trancar:** Torna a call privada (apenas convidados).\n"
                        "🔓 **Destrancar:** Torna a call pública para toda a comunidade.\n"
                        "👥 **Limite:** Define o número máximo de membros.\n"
                        "📝 **Renomear:** Altera o nome da tua call.\n"
                        "👞 **Expulsar:** Remove membros indesejados da tua call.\n\n"
                        "A call será apagada instantaneamente quando todos os membros saírem."
                    ),
                    color=discord.Color.blurple()
                )

                await voice_channel.send(embed=embed, view=PainelCallView(member.id))
            except Exception as e:
                print(f"Erro ao criar call automática: {e}")

        if before.channel and before.channel.id in self.temp_channels:
            if len(before.channel.members) == 0:
                try:
                    await before.channel.delete(reason="Call temporária vazia.")
                    del self.temp_channels[before.channel.id]
                except Exception as e:
                    print(f"Erro ao apagar canal temporário: {e}")

async def setup(bot):
    await bot.add_cog(Geral(bot))