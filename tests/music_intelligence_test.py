from core.music_intelligence import MusicIntelligence

music = MusicIntelligence()

print("\n=== BUJJI MUSIC TEST ===")

print(music.handle("Play Chuttamalle song"))

while True:

    command = input("\nMusic command or exit: ")

    if command.casefold().strip() == "exit":
        break

    print(music.handle(command))
