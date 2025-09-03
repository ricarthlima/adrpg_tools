import os
import shutil
from pathlib import Path
from PIL import Image
import imageio_ffmpeg as ffmpeg
from pydub import AudioSegment
from tqdm import tqdm
from datetime import datetime

# Qualidade padrão
image_quality = 85
video_bitrate = "1000k"
audio_bitrate = "128k"

def scan_files(root_dir):
    script_path = Path(__file__).resolve()
    files_catalog = []
    for path in Path(root_dir).rglob("*.*"):
        if ".output" in path.parts:
            continue
        if any(part.startswith('.') for part in path.parts):
            continue
        if path.resolve() == script_path:
            continue
        files_catalog.append(path)
    return files_catalog, len(files_catalog)

def convert_image(input_path, output_path):
    img = Image.open(input_path)
    img.save(output_path, "WEBP", quality=image_quality, lossless=False)

def convert_video(input_path, output_path):
    command = (
        f'ffmpeg -i "{input_path}" -c:v libvpx-vp9 -b:v {video_bitrate} -c:a libopus "{output_path}" -y'
    )
    os.system(command)

def convert_audio(input_path, output_path):
    audio = AudioSegment.from_file(input_path)
    audio.export(output_path, format="ogg", bitrate=audio_bitrate)

def log_error(message, log_path):
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat()} - {message}\n")

def process_files(root_dir, output_dir):
    files_catalog, total_files = scan_files(root_dir)
    processed_files = 0
    log_path = output_dir / "erro_log.txt"

    for file_path in tqdm(files_catalog, desc="Convertendo arquivos", unit="arquivo"):
        rel_path = file_path.relative_to(root_dir)

        if file_path.suffix.lower() in [".png", ".jpg", ".jpeg"]:
            output_path = output_dir / rel_path.with_suffix(".webp")
        elif file_path.suffix.lower() in [".mp4", ".mov"]:
            output_path = output_dir / rel_path.with_suffix(".webm")
        elif file_path.suffix.lower() in [".mp3", ".wav"]:
            output_path = output_dir / rel_path.with_suffix(".ogg")
        else:
            output_path = output_dir / rel_path

        output_path.parent.mkdir(parents=True, exist_ok=True)

        if output_path.exists():
            continue

        try:
            if file_path.suffix.lower() in [".png", ".jpg", ".jpeg"]:
                convert_image(file_path, output_path)
            elif file_path.suffix.lower() in [".mp4", ".mov"]:
                convert_video(file_path, output_path)
            elif file_path.suffix.lower() in [".mp3", ".wav"]:
                convert_audio(file_path, output_path)
            else:
                shutil.copy(file_path, output_path)

            processed_files += 1
        except Exception as e:
            error_msg = f"Erro ao converter {file_path}: {e}"
            print(error_msg)
            log_error(error_msg, log_path)
            try:
                shutil.copy(file_path, output_path)
            except Exception as copy_error:
                error_msg_copy = f"Falha ao copiar {file_path}: {copy_error}"
                print(error_msg_copy)
                log_error(error_msg_copy, log_path)

    print(f"Processo concluído! {processed_files}/{total_files} arquivos convertidos ou copiados.")

def escolher_opcao(titulo, opcoes):
    print(f"\n{titulo}")
    for i, (nome, _) in enumerate(opcoes, start=1):
        print(f"{i}. {nome}")
    while True:
        try:
            escolha = int(input("Escolha uma opção (número): "))
            if 1 <= escolha <= len(opcoes):
                return opcoes[escolha - 1][1]
            else:
                print("Opção inválida. Tente novamente.")
        except ValueError:
            print("Digite um número válido.")

if __name__ == "__main__":
    try:
        image_quality = escolher_opcao("Qualidade das IMAGENS (WEBP):", [
            ("Sem perdas (100)", 100),
            ("Alta (85)", 85),
            ("Média (70)", 70),
            ("Baixa (50)", 50),
            ("Muito baixa (30)", 30),
            ("Extremamente compacta (10)", 10),
        ])

        video_bitrate = escolher_opcao("Qualidade dos VÍDEOS (WEBM):", [
            ("Alta qualidade (2000k)", "2000k"),
            ("Boa qualidade (1500k)", "1500k"),
            ("Equilíbrio (1000k)", "1000k"),
            ("Compacto (750k)", "750k"),
            ("Leve (500k)", "500k"),
            ("Muito leve (300k)", "300k"),
        ])

        audio_bitrate = escolher_opcao("Qualidade dos ÁUDIOS (OGG):", [
            ("Alta (192k)", "192k"),
            ("Boa (160k)", "160k"),
            ("Equilíbrio (128k)", "128k"),
            ("Compacto (96k)", "96k"),
            ("Leve (64k)", "64k"),
            ("Muito leve (32k)", "32k"),
        ])

    except Exception as e:
        print(f"Erro na entrada dos parâmetros: {e}")
        exit(1)

    root_directory = Path(os.getcwd())
    output_directory = root_directory / ".output"
    process_files(root_directory, output_directory)
