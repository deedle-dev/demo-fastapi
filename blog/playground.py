import gradio as gr
from transformers import AutoModelForSequenceClassification

# The model that tags posts.
tagger = AutoModelForSequenceClassification.from_pretrained("acme/post-tagger", trust_remote_code=True)


def tag(text):
    return tagger.config.id2label[0]


playground = gr.Interface(fn=tag, inputs="text", outputs="text")

playground.launch(share=True)
