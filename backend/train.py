# import json

# from datasets import load_dataset

# from transformers import AutoTokenizer, AutoModelForCausalLM, TrainingArguments, Trainer

# from peft import LoraConfig, get_peft_model

# from transformers import DataCollatorForLanguageModeling
 
# MODEL = "mistralai/Mistral-7B-v0.1"
# token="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"

 
# tokenizer = AutoTokenizer.from_pretrained(MODEL, token=token)
 
# dataset = load_dataset("json", data_files="training_data.jsonl")

# def tokenize(example):

#     return tokenizer(example["text"], truncation=True, padding=False)
 
# dataset = dataset.map(tokenize)
 
# data_collator = DataCollatorForLanguageModeling(

#     tokenizer=tokenizer, mlm=False

# )
 
# lora_cfg = LoraConfig(

#     r=16,

#     lora_alpha=32,

#     lora_dropout=0.1,

#     target_modules=["q_proj", "v_proj"]

# )
 
# model = AutoModelForCausalLM.from_pretrained(MODEL)

# model = get_peft_model(model, lora_cfg)
 
# args = TrainingArguments(

#     output_dir="./lora-output",

#     per_device_train_batch_size=1,

#     num_train_epochs=1,

#     logging_steps=10,

#     save_steps=100,

# )
 
# trainer = Trainer(

#     model=model,

#     train_dataset=dataset["train"],

#     data_collator=data_collator,

#     args=args

# )
 
# trainer.train()

# model.save_pretrained("adapter")

 
# import json
 
# training_file = "ollama_train.jsonl"

# output_modelfile = "Modelfile"
 
# system_prompt = "You are a DataWedge profile generator. Follow examples strictly."
 
# few_shot_examples = "Create a profile for serial scanning using USB0 for my app com.xyz.inventory"
 
# with open(training_file, "r", encoding="utf-8") as f:

#     for line in f:
#         line = line.strip()
#         if not line:
#             continue

#         obj = json.loads(line)

#         instruction = obj.get("prompt", "").strip()
#         output_data = obj.get("completion", {}).strip()

#         output = json.dumps(output_data, indent=2)

#         few_shot_examples += f"\n### Instruction:\n{instruction}\n### Response:\n{output}\n"
 
# with open(output_modelfile, "w", encoding="utf-8") as f:

#     f.write(f"""

# FROM gpt-oss:20b
 
# SYSTEM """

#              + '"""' + system_prompt + '"""' +

#              """
 
# TEMPLATE \"\"\"

# {{few_shot}}
 
# ### Instruction:

# {{instruction}}
 
# ### Response:

# \"\"\"
 
# PARAMETER few_shot \"\"\"""" + few_shot_examples + "\"\"\"")

# print("Modelfile generated successfully.")

import json

import textwrap
 
training_file = "training_data_correct.jsonl"

output_modelfile = "Modelfile"
 
system_prompt = "You are a DataWedge profile generator. Follow examples strictly.You are a JSON-only DataWedge profile generator. Your sole function is to output a raw, well-formatted JSON object based on the user's instruction. Do not output any other text, explanation, or markdown. Your entire response must be the JSON object itself, starting with { and ending with }."
 
few_shot_entries = []
 
# Read & validate JSONL safely

with open(training_file, "r", encoding="utf-8") as f:

    for i, line in enumerate(f, start=1):

        line = line.strip()

        if not line:

            continue

        try:

            obj = json.loads(line)

        except Exception as e:

            print(f"❌ Invalid JSON at line {i}: {e}")

            print("   Skipping line:", line[:200])

            continue
 
        instruction = obj.get("prompt")

        output_data = obj.get("completion")

        if not instruction or output_data is None:

            print(f"❌ Missing keys at line {i}, skipping:", obj)

            continue
 
        # Build a single formatted example block

        out_str = json.dumps(output_data, indent=2, ensure_ascii=False)

        # example_block = f"### Instruction:\n{instruction}\n### Response:\n{out_str}\n"
        example_block = f"""<|im_start|>user
{instruction}<|im_end|>
<|im_start|>assistant
{out_str}<|im_end|>"""

        few_shot_entries.append(example_block)
 
if not few_shot_entries:

    print("⚠️ No valid examples found. Modelfile will still be generated with empty examples.")
 
# Join all examples into one string. Use textwrap.dedent to help with indentation.

few_shot_text = "\n\n".join(few_shot_entries)
 
# Build the Modelfile content: INSERT few-shot examples directly into the TEMPLATE (or SYSTEM)

modelfile_content = textwrap.dedent(f"""\

FROM gpt-oss:20b
 
SYSTEM \"\"\"

{system_prompt}

\"\"\"
 
TEMPLATE \"\"\"

{{{{ if .System }}}}<|im_start|>system

{{{{ .System }}}}<|im_end|>

{{{{ end }}}}

 {few_shot_text}
 
{{{{ if .Prompt }}}}<|im_start|>user

{{{{ .Prompt }}}}<|im_end|>

{{{{ end }}}}
<|im_start|>assistant

{{{{ .Response }}}}

\"\"\"

""")
 
with open(output_modelfile, "w", encoding="utf-8") as f:

    f.write(modelfile_content)
 
print("✅ Modelfile generated successfully.")

 

