import wandb

api = wandb.Api()

# Get the good run
run = api.run("claysauruswrecks/m2r-gridbench/otj7kov1")

print("Run:", run.name)
print("State:", run.state)
print("ID:", run.id)

# Get history
hist = run.history(stream="default", samples=100)
print("\nHistory rows:", len(hist))
print("Columns:", list(hist.columns))

print("\nAll rows:")
for idx, row in hist.iterrows():
    step_val = row.get("wandb_step", row.get("step", "MISSING"))
    loss_val = row.get("loss", row.get("train/loss", "MISSING"))
    norm_loss = row.get("normalized_loss", "MISSING")
    lr_val = row.get("lr", "MISSING")
    print(f"  step={step_val} loss={loss_val} norm_loss={norm_loss} lr={lr_val}")

# Check summary
print("\nSummary:", run.summary.to_dict())

# Also check the other v0-0002 run (old, 1 row)
run2 = api.run("claysauruswrecks/m2r-gridbench/zavzwjly")
print("\n\nOther v0-0002 (zavzwjly):", run2.name, run2.state)
hist2 = run2.history(stream="default", samples=100)
print("Rows:", len(hist2))
print("Columns:", list(hist2.columns))

# List all runs with full info
print("\n\nALL RUNS:")
runs = list(api.runs("claysauruswrecks/m2r-gridbench"))
for r in sorted(runs, key=lambda x: x.created_at):
    h = r.history(stream="default", samples=100)
    print(f"  {r.name} ({r.id}) | state={r.state} | rows={len(h)} | created={r.created_at}")
