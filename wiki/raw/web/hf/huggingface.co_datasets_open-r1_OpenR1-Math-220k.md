---
source_url: https://huggingface.co/datasets/open-r1/OpenR1-Math-220k
ingested: 2026-12-28
kind: web-capture
title: "open-r1/OpenR1-Math-220k"
sha256: 825eb3b40bac04191c16b07f8358082f769495bba4ca59d792186cccfac1ea59
---
[40B • Updated   •  27.7k  •  1](https://huggingface.co/mradermacher/ALIA-40b-instruct-2605-i1-GGUF)  

| problem stringlengths 15 7.47k | solution stringlengths 0 13.5k | answer stringlengths 1 261 | problem\_type stringclasses 8 				values | question\_type stringclasses 3 				values | source stringclasses 7 				values | uuid stringlengths 3 36 ⌀ | is\_reasoning\_complete listlengths 1 6 | generations listlengths 1 6 | correctness\_math\_verify listlengths 1 6 | correctness\_llama listlengths 1 2 ⌀ | finish\_reasons listlengths 2 6 ⌀ | correctness\_count int64 1 6 | messages listlengths 2 2 | 
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ## Task B-1.3.  A ship traveling along a river has covered $24 \mathrm{~km}$ upstream and $28 \mathrm{~km}$ downstream. For this journey, it took half an hour less than for traveling $30 \mathrm{~km}$ upstream and $21 \mathrm{~km}$ downstream, or half an hour more than for traveling $15 \mathrm{~km}$ upstream and $42 \... | ## Solution.  Let $t$ be the time required for the boat to travel $24 \mathrm{~km}$ upstream and $28 \mathrm{~km}$ downstream, $v_{R}$ the speed of the river, and $v_{B}$ the speed of the boat. When the boat is traveling upstream, its speed is $v_{B}-v_{R}$, and when it is traveling downstream, its speed is $v\_{B}+v\_{R... | v\_{R}=4\mathrm{\~}/\mathrm{},v\_{B}=10\mathrm{\~}/\mathrm{} | Algebra | math-word-problem | olympiads | 586fd646-76d6-5070-8c81-9993ab9d8559 | \[   true,   true \] | \[   "\<think>\nOkay, so I need to find the speed of the ship in still water and the speed of the river. Let me start by recalling that when a ship is moving upstream, its effective speed is the speed of the ship minus the speed of the river. Conversely, when moving downstream, its effective speed is the ship's speed plu... | \[   true,   false \] | null | null | 1 | \[   {     "content": "## Task B-1.3.\n\nA ship traveling along a river has covered $24 \\mathrm{~km}$ upstream and $28 \\mathrm{~km}$ downstream. For this journey, it took half an hour less than for traveling $30 \\mathrm{~km}$ upstream and $21 \\mathrm{~km}$ downstream, or half an hour more than for traveling $15 \\ma... | 
| 3. (6 points) A construction company was building a tunnel. When $\frac{1}{3}$ of the tunnel was completed at the original speed, they started using new equipment, which increased the construction speed by $20 \%$ and reduced the working hours to $80 \%$ of the original. As a result, it took a total of 185 days to comp... | 3. (6 points) A construction company builds a tunnel. When $\frac{1}{3}$ of the tunnel is completed at the original speed, new equipment is used, increasing the construction speed by $20 \%$ and reducing the daily working hours to $80 \%$ of the original. As a result, the tunnel is completed in 185 days. If the new equ... | 180 | Algebra | math-word-problem | olympiads | 1d57f4b3-c516-5522-91cc-a60dd91f6f66 | \[   true,   true \] | \[   "\<think>\nOkay, let me try to figure out this problem. So, a construction company was building a tunnel. When 1/3 of the tunnel was completed at the original speed, they started using new equipment. This new equipment increased their construction speed by 20% and reduced their working hours to 80% of the original. ... | \[   true,   true \] | null | null | 2 | \[   {     "content": "3. (6 points) A construction company was building a tunnel. When $\\frac{1}{3}$ of the tunnel was completed at the original speed, they started using new equipment, which increased the construction speed by $20 \\%$ and reduced the working hours to $80 \\%$ of the original. As a result, it took a ... | 
| "Prove that number $1$ can be represented as a sum of a finite number $n$ of real numbers, less than(...TRUNCATED) | "1. \*\*Restate the problem in a more manageable form:\*\*\n   We need to prove that the number \$1\$ (...TRUNCATED) | 8 | Number Theory | math-word-problem | aops\_forum | 1cd82e3d-2e7a-5eca-9571-62f5669824c4 | \[   true,   false \] | \["\<think>\nOkay, so the problem is to prove that the number 1 can be represented as a sum of a finit(...TRUNCATED) | \[   true,   false \] | null | null | 1 | \[{"content":"Prove that number $1$ can be represented as a sum of a finite number $n$ of real number(...TRUNCATED) | 
| "4. Given the three sides of an obtuse triangle are 3, $4, x$, then the range of values for $x$ is ((...TRUNCATED) | $D$ | D | Geometry | MCQ | cn\_contest | ea24dff6-9e4d-5c55-9ec0-c4d55424997a | \[   true,   true \] | \["\<think>\nOkay, so I have this problem here where I need to find the range of values for x, given t(...TRUNCATED) | \[   true,   true \] | null | null | 2 | \[{"content":"4. Given the three sides of an obtuse triangle are 3, $4, x$, then the range of values (...TRUNCATED) | 
| "1. Solve the equation: $\\frac{8 x+13}{3}=\\frac{19-12 x}{2}-\\left(16 x-\\frac{7-4 x}{6}\\right)$.(...TRUNCATED) | "1. $\\frac{8 x+13}{3}=\\frac{19-12 x}{2}-\\left(16 x-\\frac{7-4 x}{6}\\right)$\n\n$\\frac{8 x+13}{3(...TRUNCATED) | \frac{1}{4} | Algebra | math-word-problem | olympiads | a583d65c-9b4c-56ce-8263-47edbc22baa3 | \[   true,   true \] | \["\<think>\nOkay, so I need to solve this equation: (8x + 13)/3 = (19 - 12x)/2 - (16x - (7 - 4x)/6). (...TRUNCATED) | \[   true,   true \] | null | null | 2 | \[{"content":"1. Solve the equation: $\\frac{8 x+13}{3}=\\frac{19-12 x}{2}-\\left(16 x-\\frac{7-4 x}{(...TRUNCATED) | 
| "A right-angled triangle has side lengths that are integers. What could be the last digit of the are(...TRUNCATED) | "Let the lengths of the legs be $a$ and $b$, and the length of the hypotenuse be $c$. According to t(...TRUNCATED) | 0 | Geometry | math-word-problem | olympiads | 79e837be-2801-5a6a-bc7a-0acee3cdd5fd | \[   true,   true \] | \["\<think>\nOkay, so I need to figure out the possible last digits of the area of a right-angled tria(...TRUNCATED) | \[   true,   true \] | null | null | 2 | \[{"content":"A right-angled triangle has side lengths that are integers. What could be the last digi(...TRUNCATED) | 
| "Let $a_n\\ (n\\geq 1)$ be the value for which $\\int_x^{2x} e^{-t^n}dt\\ (x\\geq 0)$ is maximal. Fi(...TRUNCATED) | "1. Define the integral \$ I_n(x) = \\int_x^{2x} e^{-t^n} \\, dt \$. We need to find the value of (...TRUNCATED) | -\ln 2 | Calculus | math-word-problem | aops\_forum | 167ecbbb-4270-534f-afa5-75d01d968ab5 | \[   true,   true,   true,   true \] | \["\<think>\nOkay, so I need to find the limit as n approaches infinity of the natural logarithm of a\_(...TRUNCATED) | \[   true,   true,   true,   true \] | null | null | 4 | \[{"content":"Let $a_n\\ (n\\geq 1)$ be the value for which $\\int_x^{2x} e^{-t^n}dt\\ (x\\geq 0)$ is(...TRUNCATED) | 
| "11. Given that the internal angles $A, B, C$ of $\\triangle ABC$ have opposite sides $a, b, c$ resp(...TRUNCATED) | "(1) $\\sqrt{3} \\sin B \\cos \\frac{A+B}{2}=\\sin C \\sin B \\Rightarrow \\sqrt{3} \\sin \\frac{C}{(...TRUNCATED) | \sinA=\frac{1}{2}or\sinA=1 | Geometry | math-word-problem | olympiads | 84f224e8-719b-5b42-a410-27816014bdd3 | \[   true,   true \] | \["\<think>\nOkay, so I have this triangle ABC, with angles A, B, C opposite sides a, b, c respectivel(...TRUNCATED) | \[   true,   true \] | null | \[   "stop",   "stop" \] | 2 | \[{"content":"11. Given that the internal angles $A, B, C$ of $\\triangle ABC$ have opposite sides $a(...TRUNCATED) | 
| "Task B-4.2. Let $n$ be the number obtained by writing 2013 zeros between every two digits of the nu(...TRUNCATED) | "## Solution.\n\nIf between every two digits of the number 14641 we write 2013 zeros, we get a numbe(...TRUNCATED) | x\_{1,2}=\(10^{2014}+1),\quadx\_{3,4}=\(10^{2014}+1)\cdoti | Algebra | math-word-problem | olympiads | f769fc87-fed5-5b73-8403-372cdd409800 | \[   true,   true \] | \["\<think>\nOkay, let's see. I need to find all complex solutions to the equation x⁴ = n, where n i(...TRUNCATED) | \[   false,   false \] | \[   true,   false \] | null | 1 | \[{"content":"Task B-4.2. Let $n$ be the number obtained by writing 2013 zeros between every two digi(...TRUNCATED) | 
| "6. As shown in Figure 2, let $P$ be a point inside the equilateral $\\triangle ABC$ with side lengt(...TRUNCATED) | "$$\n6.11 \\sqrt{3} \\text {. }\n$$\n\nFor the equilateral $\\triangle ABC$ with a height of $12 \\t(...TRUNCATED) | 11 \sqrt{3} | Geometry | math-word-problem | cn\_contest | 2a4c0374-d9ea-538e-8e0f-0811359d6cf6 | \[   true,   false \] | \["\<think>\nOkay, let me try to solve this geometry problem. So, we have an equilateral triangle ABC (...TRUNCATED) | \[   true,   false \] | null | null | 1 | \[{"content":"6. As shown in Figure 2, let $P$ be a point inside the equilateral $\\triangle ABC$ wit(...TRUNCATED) | 

[Expand in Data Studio](https://huggingface.co/datasets/open-r1/OpenR1-Math-220k/viewer/default/train)

# 
		
	
	
		OpenR1-Math-220k

## 
		
	
	
		Dataset description

OpenR1-Math-220k is a large-scale dataset for mathematical reasoning. It consists of 220k math problems with two to four reasoning traces generated by [DeepSeek R1](https://huggingface.co/deepseek-ai/DeepSeek-R1) for problems from NuminaMath 1.5. 
The traces were verified using [Math Verify](https://github.com/huggingface/Math-Verify) for most samples and [Llama-3.3-70B-Instruct](https://huggingface.co/meta-llama/Llama-3.3-70B-Instruct) as a judge for 12% of the samples, and each problem contains at least one reasoning trace with a correct answer.

The dataset consists of two splits:

- `default` with 94k problems and that achieves the best performance after SFT.
- `extended` with 131k samples where we add data sources like `cn_k12`. This provides more reasoning traces, but we found that the performance after SFT to be lower than the `default` subset, likely because the questions from `cn_k12` are less difficult than other sources.

You can load the dataset as follows:

```python
from datasets import load_dataset
ds = load_dataset("open-r1/OpenR1-Math-220k", "default")
```
## 
		
	
	
		Dataset curation

To build OpenR1-Math-220k, we prompt [DeepSeek R1](https://huggingface.co/deepseek-ai/DeepSeek-R1) model to generate solutions for 400k problems from [NuminaMath 1.5](https://huggingface.co/datasets/AI-MO/NuminaMath-1.5) using [SGLang](https://github.com/sgl-project/sglang), the generation code is available [here](https://github.com/huggingface/open-r1/tree/main/slurm). We follow the model card’s recommended generation parameters and prepend the following instruction to the user prompt:

`"Please reason step by step, and put your final answer within \boxed{}."`

We set a 16k token limit per generation, as our analysis showed that only 75% of problems could be solved in under 8k tokens, and most of the remaining problems required the full 16k tokens. We were able to generate 25 solutions per hour per H100, enabling us to generate 300k problem solutions per day on 512 H100s.

We generate two solutions per problem—and in some cases, four—to provide flexibility in filtering and training. This approach allows for rejection sampling, similar to DeepSeek R1’s methodology, and also makes the dataset suitable for preference optimisation methods like DPO.

## 
		
	
	
		License

The dataset is licensed under Apache 2.0

- Downloads last month
  511,619
