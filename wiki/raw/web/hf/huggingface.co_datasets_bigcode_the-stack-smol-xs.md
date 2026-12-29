---
source_url: https://huggingface.co/datasets/bigcode/the-stack-smol-xs
ingested: 2026-12-28
kind: web-capture
title: "bigcode/the-stack-smol-xs"
sha256: 096046aceaa98d473ad773cda306a4f859dd04de3a5b0c979db9b0d8a96a4d5c
---
[27B • Updated   •  3.65k](https://huggingface.co/mradermacher/Unbound-v1.12.0-27B-i1-GGUF)    

Dataset Viewer

## The dataset viewer is not available for this dataset.

Cannot get the config names for the dataset.

```
Error code:   ConfigNamesError
Exception:    RuntimeError
Message:      Dataset scripts are no longer supported, but found the-stack-smol-xs.py
Traceback:    Traceback (most recent call last):
                File "/src/services/worker/src/worker/job_runners/dataset/config_names.py", line 67, in compute_config_names_response
                  config_names = get_dataset_config_names(
                      path=dataset,
                      token=hf_token,
                  )
                File "/usr/local/lib/python3.14/site-packages/datasets/inspect.py", line 161, in get_dataset_config_names
                  dataset_module = dataset_module_factory(
                      path,
                  ...<4 lines>...
                      **download_kwargs,
                  )
                File "/usr/local/lib/python3.14/site-packages/datasets/load.py", line 1182, in dataset_module_factory
                  raise e1 from None
                File "/usr/local/lib/python3.14/site-packages/datasets/load.py", line 1142, in dataset_module_factory
                  raise RuntimeError(f"Dataset scripts are no longer supported, but found {filename}")
              RuntimeError: Dataset scripts are no longer supported, but found the-stack-smol-xs.py
```
Need help to make the dataset viewer work? Make sure to review [how to configure the dataset viewer](https://huggingface.co/docs/hub/datasets-data-files-configuration), and [open a discussion](https://huggingface.co/datasets/bigcode/the-stack-smol-xs/discussions/new?title=Dataset+Viewer+issue%3A+ConfigNamesError&description=The+dataset+viewer+is+not+working.%0A%0AError+details%3A%0A%0A%60%60%60%0AError+code%3A+++ConfigNamesError%0AException%3A++++RuntimeError%0AMessage%3A++++++Dataset+scripts+are+no+longer+supported%2C+but+found+the-stack-smol-xs.py%0ATraceback%3A++++Traceback+%28most+recent+call+last%29%3A%0A++++++++++++++++File+%22%2Fsrc%2Fservices%2Fworker%2Fsrc%2Fworker%2Fjob_runners%2Fdataset%2Fconfig_names.py%22%2C+line+67%2C+in+compute_config_names_response%0A++++++++++++++++++config_names+%3D+get_dataset_config_names%28%0A++++++++++++++++++++++path%3Ddataset%2C%0A++++++++++++++++++++++token%3Dhf_token%2C%0A++++++++++++++++++%29%0A++++++++++++++++File+%22%2Fusr%2Flocal%2Flib%2Fpython3.14%2Fsite-packages%2Fdatasets%2Finspect.py%22%2C+line+161%2C+in+get_dataset_config_names%0A++++++++++++++++++dataset_module+%3D+dataset_module_factory%28%0A++++++++++++++++++++++path%2C%0A++++++++++++++++++...%3C4+lines%3E...%0A++++++++++++++++++++++**download_kwargs%2C%0A++++++++++++++++++%29%0A++++++++++++++++File+%22%2Fusr%2Flocal%2Flib%2Fpython3.14%2Fsite-packages%2Fdatasets%2Fload.py%22%2C+line+1182%2C+in+dataset_module_factory%0A++++++++++++++++++raise+e1+from+None%0A++++++++++++++++File+%22%2Fusr%2Flocal%2Flib%2Fpython3.14%2Fsite-packages%2Fdatasets%2Fload.py%22%2C+line+1142%2C+in+dataset_module_factory%0A++++++++++++++++++raise+RuntimeError%28f%22Dataset+scripts+are+no+longer+supported%2C+but+found+%7Bfilename%7D%22%29%0A++++++++++++++RuntimeError%3A+Dataset+scripts+are+no+longer+supported%2C+but+found+the-stack-smol-xs.py%0A%60%60%60%0A%0A%0Acc+%40lhoestq+%40cfahlgren1.) for direct support.

## 
		
	
	
		Dataset Description

A small subset  of [the-stack](https://huggingface.co/datasets/bigcode/the-stack) dataset, with 87 programming languages, each  has 100 random samples from the original dataset for visualization.

## 
		
	
	
		Languages

The dataset contains 87 programming languages:

```
'ada', 'agda', 'alloy', 'antlr', 'applescript', 'assembly', 'augeas', 'awk', 'batchfile', 'bison', 'bluespec', 'c',
'c++', 'c-sharp', 'clojure', 'cmake', 'coffeescript', 'common-lisp', 'css', 'cuda', 'dart', 'dockerfile', 'elixir',
'elm', 'emacs-lisp','erlang', 'f-sharp', 'fortran', 'glsl', 'go', 'groovy', 'haskell','html', 'idris', 'isabelle', 'java', 
'java-server-pages', 'javascript', 'julia', 'kotlin', 'lean', 'literate-agda', 'literate-coffeescript', 'literate-haskell',
 'lua', 'makefile', 'maple', 'markdown', 'mathematica', 'matlab', 'ocaml', 'pascal', 'perl', 'php', 'powershell', 'prolog',
  'protocol-buffer', 'python', 'r', 'racket', 'restructuredtext', 'rmarkdown', 'ruby', 'rust', 'sas', 'scala', 'scheme', 
  'shell', 'smalltalk', 'solidity', 'sparql', 'sql', 'stan', 'standard-ml', 'stata', 'systemverilog', 'tcl', 'tcsh', 'tex', 
  'thrift', 'typescript', 'verilog', 'vhdl', 'visual-basic', 'xslt', 'yacc', 'zig'
```
## 
		
	
	
		Dataset Structure

You can specify which language you want to load, python is loaded by default:

```python
# to load go:
from datasets import load_dataset
load_dataset("bigcode/the-stack-smol-xs", "go")
DatasetDict({
    train: Dataset({
        features: ['content', 'lang', 'size', 'ext', 'max_stars_count', 'avg_line_length', 'max_line_length', 'alphanum_fraction'],
        num_rows: 100
    })
})
```
- Downloads last month
  7,847
