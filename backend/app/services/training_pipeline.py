"""QLoRA fine-tuning pipeline for Mistral-7B.

Production-quality training code designed to run on GPU (Colab/cloud).
Not imported at backend startup — only used by standalone scripts.
"""
from dataclasses import dataclass


@dataclass
class TrainingConfig:
    base_model: str = "mistralai/Mistral-7B-v0.1"
    lora_r: int = 16
    lora_alpha: int = 32
    lora_dropout: float = 0.05
    learning_rate: float = 2e-4
    num_epochs: int = 3
    batch_size: int = 4
    max_seq_length: int = 512
    warmup_steps: int = 10
    weight_decay: float = 0.01
    quantization: str = "4bit"
    output_dir: str = "./adapters"
    logging_steps: int = 5


def get_bnb_config():
    import torch
    from transformers import BitsAndBytesConfig

    if TrainingConfig.quantization == "4bit":
        return BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.bfloat16,
        )
    elif TrainingConfig.quantization == "8bit":
        return BitsAndBytesConfig(load_in_8bit=True)
    return None


def get_lora_config(config: TrainingConfig):
    from peft import LoraConfig, TaskType

    return LoraConfig(
        r=config.lora_r,
        lora_alpha=config.lora_alpha,
        lora_dropout=config.lora_dropout,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
        task_type=TaskType.CAUSAL_LM,
        bias="none",
    )


def load_base_model(config: TrainingConfig):
    from transformers import AutoModelForCausalLM, AutoTokenizer

    bnb_config = get_bnb_config()
    model = AutoModelForCausalLM.from_pretrained(
        config.base_model,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
    )
    model.config.use_cache = False

    tokenizer = AutoTokenizer.from_pretrained(config.base_model)
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    return model, tokenizer


def create_trainer(model, tokenizer, lora_config, train_dataset, val_dataset, config: TrainingConfig):
    from transformers import TrainingArguments
    from peft import get_peft_model
    from trl import SFTTrainer

    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    training_args = TrainingArguments(
        output_dir=config.output_dir,
        num_train_epochs=config.num_epochs,
        per_device_train_batch_size=config.batch_size,
        gradient_accumulation_steps=4,
        learning_rate=config.learning_rate,
        weight_decay=config.weight_decay,
        warmup_steps=config.warmup_steps,
        logging_steps=config.logging_steps,
        save_strategy="epoch",
        evaluation_strategy="epoch",
        fp16=True,
        optim="paged_adamw_32bit",
        lr_scheduler_type="cosine",
        report_to="none",
    )

    return SFTTrainer(
        model=model,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        args=training_args,
        tokenizer=tokenizer,
        max_seq_length=config.max_seq_length,
        dataset_text_field="text",
    )


def run_training(config: TrainingConfig):
    from app.services.dataset_prep import prepare_dataset

    print(f"Loading base model: {config.base_model}")
    model, tokenizer = load_base_model(config)

    print("Preparing dataset...")
    train_ds, val_ds = prepare_dataset(max_samples=1000)

    print("Configuring LoRA...")
    lora_config = get_lora_config(config)

    print("Creating trainer...")
    trainer = create_trainer(model, tokenizer, lora_config, train_ds, val_ds, config)

    print("Starting training...")
    trainer.train()

    print(f"Saving adapter to {config.output_dir}")
    trainer.model.save_pretrained(config.output_dir)
    tokenizer.save_pretrained(config.output_dir)

    return trainer.state.log_history
