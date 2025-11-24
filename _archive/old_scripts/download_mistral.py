#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Download Mistral-7B-Instruct-v0.2 model
Best French language model for legal Q&A
"""

import sys
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

print("="*80)
print("DOWNLOADING MISTRAL-7B-INSTRUCT-v0.2")
print("="*80)
print("Model: mistralai/Mistral-7B-Instruct-v0.2")
print("Size: ~14GB")
print("Language: EXCELLENT French support")
print("="*80)

model_name = "mistralai/Mistral-7B-Instruct-v0.2"

print("\n1. Downloading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(model_name)
print("✓ Tokenizer downloaded")

print("\n2. Downloading model (this will take 20-40 minutes)...")
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    device_map="auto" if torch.cuda.is_available() else None,
    low_cpu_mem_usage=True
)
print("✓ Model downloaded")

print("\n" + "="*80)
print("✓ DOWNLOAD COMPLETE!")
print("="*80)
print("Model ready for French legal Q&A")
