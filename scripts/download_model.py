from transformers import AutoTokenizer, AutoModelForCausalLM

print("Downloading Phi-3 Mini 4k...")

model_name = "microsoft/Phi-3-mini-4k-instruct"

tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    trust_remote_code=True,
    torch_dtype="auto",
    device_map="auto"
)

print("Download complete!")
