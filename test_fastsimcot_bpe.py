"""Test FastSimCoT BPE checkpoint for autoregressive generation."""
import sys
sys.path.insert(0, '/Users/couchetard/openagent-workspace/private/littlemachines')

import torch
from m2r.model.fast_simcot_model import FastSimCoTModel
from m2r.config import ModelConfig
from m2r.data.tokenizer import build_tokenizer
from m2r.infer import generate


def main():
    device = 'cpu'
    checkpoint_path = '/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints/best_fastsimcot__d256__6l256__lr0p0001__bpe__1024__20261026_0347.pt'
    
    # Load checkpoint
    ckpt = torch.load(checkpoint_path, map_location=device, weights_only=False)
    cfg_dict = ckpt['config']
    print(f"Checkpoint config: model_type={cfg_dict.get('model_type')}, vocab_size={cfg_dict.get('vocab_size', 'N/A')}")
    
    # Build model
    model_cfg = ModelConfig(
        d_model=cfg_dict.get('d_model', 256),
        n_layers=cfg_dict.get('n_layers', 6),
        layer_types=cfg_dict.get('layer_types', tuple(['swa'] * 6)),
        q_heads=cfg_dict.get('q_heads', 2),
        d_head=cfg_dict.get('d_head', 32),
        kv_heads=cfg_dict.get('kv_heads', 1),
        window=cfg_dict.get('window', 256),
        d_state=cfg_dict.get('d_state', 32),
        d_ff=cfg_dict.get('d_ff', 640),
        vocab_size=cfg_dict.get('vocab_size', 16384),
        rms_eps=cfg_dict.get('rms_eps', 1e-6),
        rope_base=cfg_dict.get('rope_base', 10000.0),
        readout=cfg_dict.get('readout', 'tied'),
        act=cfg_dict.get('act', 'relu2'),
    )
    
    model = FastSimCoTModel(model_cfg)
    model.load_state_dict(ckpt['model_state_dict'])
    model.to(device)
    model.eval()
    
    # Build tokenizer
    tokenizer = build_tokenizer(cfg_dict.get('tokenizer', 'amx_bpe'))
    
    # Test prompt
    prompt = "If I have 3 apples and I eat 1, how many do I have left?"
    print(f"Prompt: {prompt}")
    print()
    
    # Generate
    output = generate(
        model,
        tokenizer,
        prompt,
        device=device,
        max_new_tokens=100,
        temperature=0.7,
        top_k=50,
    )
    
    print(f"Output: {output}")
    
    # Check for collapse patterns
    if output.count(output[0]) > 20:
        print(f"\nCOLLAPSE DETECTED: Repeated '{output[0]}' {output.count(output[0])} times")
    else:
        print(f"\nNo obvious collapse detected.")


if __name__ == '__main__':
    main()
