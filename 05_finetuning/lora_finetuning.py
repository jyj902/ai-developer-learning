"""LoRA/QLoRA 파인튜닝 실습 모듈.

오픈소스 LLM을 LoRA로 효율적으로 파인튜닝하는 방법을 학습한다:
- 데이터셋 준비 (Alpaca 형식)
- LoRA 어댑터 설정
- 학습 실행
- 모델 저장 및 병합

주의: GPU가 필요합니다. `uv sync --extra finetuning`으로 의존성을 설치하세요.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

load_dotenv()

console = Console()


def check_gpu() -> bool:
    """GPU 사용 가능 여부 확인."""
    try:
        import torch

        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            gpu_memory = torch.cuda.get_device_properties(0).total_mem / 1024**3
            console.print(f"  [green]GPU: {gpu_name} ({gpu_memory:.1f}GB)[/green]")
            return True
        elif torch.backends.mps.is_available():
            console.print("  [yellow]MPS (Apple Silicon) 사용 가능[/yellow]")
            return True
        else:
            console.print("  [red]GPU를 찾을 수 없습니다. CPU로 진행합니다.[/red]")
            return False
    except ImportError:
        console.print("  [red]torch가 설치되지 않았습니다. `uv sync --extra finetuning`을 실행하세요.[/red]")
        return False


def prepare_dataset() -> list[dict[str, str]]:
    """학습용 데이터셋 준비 (Alpaca 형식).

    실습용 한국어 데이터셋을 생성한다.
    실제로는 Hugging Face datasets에서 로드하거나, 자체 데이터를 준비한다.
    """
    # Alpaca 형식: instruction, input(optional), output
    dataset = [
        {
            "instruction": "다음 기술 용어를 한국어로 쉽게 설명해주세요.",
            "input": "RAG (Retrieval-Augmented Generation)",
            "output": "RAG는 '검색 증강 생성'이라는 뜻으로, AI가 답변할 때 외부 문서를 검색해서 참고하는 기술입니다. 이를 통해 더 정확하고 최신 정보를 반영한 답변을 생성할 수 있습니다.",
        },
        {
            "instruction": "다음 기술 용어를 한국어로 쉽게 설명해주세요.",
            "input": "Vector Database",
            "output": "벡터 데이터베이스는 텍스트나 이미지를 숫자 배열(벡터)로 변환하여 저장하고, 의미가 비슷한 데이터를 빠르게 찾을 수 있는 특수한 데이터베이스입니다.",
        },
        {
            "instruction": "다음 Python 코드의 문제점을 설명하고 개선하세요.",
            "input": "def get_data():\n    data = open('file.txt').read()\n    return data",
            "output": "문제점: 1) 파일을 닫지 않아 리소스 누수 발생, 2) 에러 처리 없음, 3) 인코딩 미지정.\n\n개선:\n```python\ndef get_data() -> str:\n    with open('file.txt', encoding='utf-8') as f:\n        return f.read()\n```\nwith문으로 자동 리소스 정리, 인코딩 명시, 타입 힌팅 추가.",
        },
        {
            "instruction": "AI 면접 질문에 답변하세요.",
            "input": "Transformer의 Self-Attention 메커니즘을 설명해주세요.",
            "output": "Self-Attention은 입력 시퀀스의 각 토큰이 다른 모든 토큰과의 관련성을 계산하는 메커니즘입니다. Query, Key, Value 세 벡터를 생성하고, Query와 Key의 내적으로 Attention Score를 구한 뒤, Softmax를 적용하여 Value에 가중합을 구합니다. 이를 통해 문맥에 따라 중요한 토큰에 더 높은 가중치를 부여할 수 있습니다.",
        },
    ]

    console.print(f"  [green]{len(dataset)}개의 학습 샘플 준비 완료[/green]")
    return dataset


def format_prompt(sample: dict[str, str]) -> str:
    """Alpaca 형식의 데이터를 학습용 프롬프트로 변환."""
    if sample.get("input"):
        return (
            f"### Instruction:\n{sample['instruction']}\n\n"
            f"### Input:\n{sample['input']}\n\n"
            f"### Response:\n{sample['output']}"
        )
    return (
        f"### Instruction:\n{sample['instruction']}\n\n"
        f"### Response:\n{sample['output']}"
    )


def run_lora_finetuning() -> None:
    """LoRA 파인튜닝 실행.

    QLoRA(4비트 양자화 + LoRA)로 메모리 효율적 파인튜닝을 수행한다.
    """
    try:
        import torch
        from datasets import Dataset
        from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
        from transformers import (
            AutoModelForCausalLM,
            AutoTokenizer,
            BitsAndBytesConfig,
            TrainingArguments,
        )
        from trl import SFTTrainer
    except ImportError as e:
        console.print(f"  [red]필요한 패키지 미설치: {e}[/red]")
        console.print("  [yellow]실행: uv sync --extra finetuning[/yellow]")
        return

    # === 모델 설정 ===
    # 실습용으로 작은 모델 사용 (실제로는 Llama-3, Qwen 등 사용)
    model_name = "microsoft/DialoGPT-small"  # 실습용 경량 모델

    console.print(f"\n  [cyan]모델 로드: {model_name}[/cyan]")

    # 토크나이저 로드
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # QLoRA 양자화 설정 (GPU 필요)
    use_quantization = torch.cuda.is_available()

    if use_quantization:
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
        )
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            quantization_config=bnb_config,
            device_map="auto",
        )
        model = prepare_model_for_kbit_training(model)
    else:
        model = AutoModelForCausalLM.from_pretrained(model_name)

    # === LoRA 설정 ===
    lora_config = LoraConfig(
        r=16,                    # LoRA rank (낮을수록 경량, 높을수록 표현력 증가)
        lora_alpha=32,           # 스케일링 팩터
        target_modules=["c_attn"],  # LoRA를 적용할 레이어
        lora_dropout=0.05,       # 드롭아웃
        bias="none",
        task_type="CAUSAL_LM",
    )

    # LoRA 적용
    model = get_peft_model(model, lora_config)
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_params = sum(p.numel() for p in model.parameters())
    console.print(
        f"  [green]학습 가능 파라미터: {trainable_params:,} / {total_params:,} "
        f"({100 * trainable_params / total_params:.2f}%)[/green]"
    )

    # === 데이터셋 준비 ===
    raw_dataset = prepare_dataset()
    formatted_texts = [format_prompt(s) for s in raw_dataset]
    dataset = Dataset.from_dict({"text": formatted_texts})

    # === 학습 설정 ===
    output_dir = "./lora_output"
    training_args = TrainingArguments(
        output_dir=output_dir,
        num_train_epochs=3,
        per_device_train_batch_size=2,
        gradient_accumulation_steps=2,
        learning_rate=2e-4,
        fp16=torch.cuda.is_available(),
        logging_steps=1,
        save_strategy="epoch",
        report_to="none",  # MLflow 등과 연동 가능
    )

    # === 학습 실행 ===
    console.print("\n  [cyan]학습 시작...[/cyan]")
    trainer = SFTTrainer(
        model=model,
        train_dataset=dataset,
        args=training_args,
        tokenizer=tokenizer,
    )

    trainer.train()

    # === 모델 저장 ===
    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)
    console.print(f"  [green]모델 저장 완료: {output_dir}[/green]")


def main() -> None:
    """LoRA 파인튜닝 실습 메인 함수."""
    console.print(Panel("LoRA/QLoRA 파인튜닝 실습", style="bold blue"))

    # GPU 확인
    console.print("\n[bold cyan]1. GPU 확인[/bold cyan]")
    check_gpu()

    # 데이터셋 미리보기
    console.print("\n[bold cyan]2. 데이터셋 미리보기[/bold cyan]")
    dataset = prepare_dataset()
    for i, sample in enumerate(dataset[:2]):
        console.print(f"\n  [dim]--- 샘플 {i + 1} ---[/dim]")
        console.print(f"  Instruction: {sample['instruction']}")
        console.print(f"  Input: {sample.get('input', 'N/A')[:50]}...")
        console.print(f"  Output: {sample['output'][:50]}...")

    # 파인튜닝 실행
    console.print("\n[bold cyan]3. LoRA 파인튜닝 실행[/bold cyan]")
    run_lora_finetuning()

    console.print("\n[bold green]LoRA 파인튜닝 실습 완료![/bold green]")


if __name__ == "__main__":
    main()
