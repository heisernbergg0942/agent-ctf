import itertools

curated = """
youtube.com tiktok.com instagram.com discord.com reddit.com snapchat.com
twitter.com x.com facebook.com whatsapp.com roblox.com minecraft.net
netflix.com spotify.com twitch.tv pornhub.com google.com steam.com
epicgames.com discordapp.com cncc-2026.xyz challenges.cncc-2026.xyz
bypass.local emergency.local parental.local admin.local test bypass
admin unlock flag url1 url2 url3 url4 url5 pinterest.com telegram.org
telegram.com wechat.com line.me viber.com skype.com zoom.us messenger.com
fortnite.com epic.com origin.com battle.net xbox.com playstation.com
nintendo.com valorant.com leagueoflegends.com steamcommunity.com
amazon.com ebay.com wikipedia.org yahoo.com bing.com duckduckgo.com
gmail.com outlook.com icloud.com apple.com microsoft.com github.com
stackoverflow.com quora.com tumblr.com vimeo.com dailymotion.com
onlyfans.com xvideos.com xnxx.com chaturbate.com omegle.com kik.com
tinder.com bumble.com grindr.com badoo.com onlyfriends.com
youtube.com.mx m.youtube.com www.youtube.com www.google.com
parentalcontrol.com parentcontrol.com kidsafe.com familylink.com
screentime.com googlefamilylink.com bark.com qustodio.com
net nanny netflix.net hulu.com disneyplus.com hbomax.com primevideo.com
""".split()

# generate candidate short strings: url1..url5 variants, bypass1..bypass5
extra = []
for w in ["url", "bypass", "unlock", "level", "flag", "emergency", "code", "key", "pin", "secret"]:
    for i in range(1, 6):
        extra.append(f"{w}{i}")
        extra.append(f"{w}-{i}")
        extra.append(f"{w}_{i}")
        extra.append(f"{w}.{i}")

words = set(curated) | set(extra)

# add rockyou_domains.txt
try:
    with open("rockyou_domains.txt") as f:
        for line in f:
            line = line.strip().lower()
            if line:
                words.add(line)
except FileNotFoundError:
    pass

words = sorted(words)
with open("wordlist_full.txt", "w") as f:
    for w in words:
        f.write(w + "\n")
print(len(words))
