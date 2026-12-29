---
source_url: https://huggingface.co/datasets/notefill/eduadapt
ingested: 2026-12-28
kind: web-capture
title: "notefill/eduadapt"
sha256: 757f3ab22e09892a9b0df67dea4ed8f89e0415c5234a7e8df3ff6e0a50cc02f8
---
#  [Datasets:](https://huggingface.co/datasets) 


[Duplicate](https://huggingface.co/datasets/notefill/eduadapt?duplicate=true)

## The full dataset viewer is not available (click to read why). Only showing a preview of the rows.

```
Error code:   DatasetGenerationCastError
Exception:    DatasetGenerationCastError
Message:      An error occurred while generating the dataset
All the data files must have the same columns, but at some point there are 1 new columns ({'evaluation'}) and 2 missing columns ({'questions', 'grade_level'}).
This happened while the json dataset builder was generating data using
hf://datasets/notefill/eduadapt/Grade_6_to_8_biology.jsonl (at revision 62d470b74abf25e3cf7fb5fac42f3c21e4ef0bc2)
Please either edit the data files to have matching columns, or separate them into different configurations (see docs at https://hf.co/docs/hub/datasets-manual-configuration#multiple-configurations)
Traceback:    Traceback (most recent call last):
                File "/usr/local/lib/python3.12/site-packages/datasets/builder.py", line 1831, in _prepare_split_single
                  writer.write_table(table)
                File "/usr/local/lib/python3.12/site-packages/datasets/arrow_writer.py", line 714, in write_table
                  pa_table = table_cast(pa_table, self._schema)
                             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                File "/usr/local/lib/python3.12/site-packages/datasets/table.py", line 2272, in table_cast
                  return cast_table_to_schema(table, schema)
                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                File "/usr/local/lib/python3.12/site-packages/datasets/table.py", line 2218, in cast_table_to_schema
                  raise CastError(
              datasets.table.CastError: Couldn't cast
              id: int64
              title: string
              evaluation: list<item: struct<article: string, grade_level: string, questions: list<item: struct<type: string, q (... 274 chars omitted)
                child 0, item: struct<article: string, grade_level: string, questions: list<item: struct<type: string, question: st (... 262 chars omitted)
                    child 0, article: string
                    child 1, grade_level: string
                    child 2, questions: list<item: struct<type: string, question: string, options: list<item: string>, correct_option: strin (... 19 chars omitted)
                        child 0, item: struct<type: string, question: string, options: list<item: string>, correct_option: string, answer:  (... 7 chars omitted)
                            child 0, type: string
                            child 1, question: string
                            child 2, options: list<item: string>
                                child 0, item: string
                            child 3, correct_option: string
                            child 4, answer: string
                    child 3, ratings: list<item: int64>
                        child 0, item: int64
                    child 4, rationales: list<item: string>
                        child 0, item: string
                    child 5, model_name: string
                    child 6, classification: list<item: struct<question: string, answer: string, dependent: string, subject: string>>
                        child 0, item: struct<question: string, answer: string, dependent: string, subject: string>
                            child 0, question: string
                            child 1, answer: string
                            child 2, dependent: string
                            child 3, subject: string
              to
              {'id': Value('int64'), 'title': Value('string'), 'grade_level': Value('string'), 'questions': List({'type': Value('string'), 'question': Value('string'), 'answer': Value('string'), 'options': List(Value('string')), 'correct_answer': Value('string')})}
              because column names don't match
              
              During handling of the above exception, another exception occurred:
              
              Traceback (most recent call last):
                File "/src/services/worker/src/worker/job_runners/config/parquet_and_info.py", line 1455, in compute_config_parquet_and_info_response
                  parquet_operations = convert_to_parquet(builder)
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^
                File "/src/services/worker/src/worker/job_runners/config/parquet_and_info.py", line 1054, in convert_to_parquet
                  builder.download_and_prepare(
                File "/usr/local/lib/python3.12/site-packages/datasets/builder.py", line 894, in download_and_prepare
                  self._download_and_prepare(
                File "/usr/local/lib/python3.12/site-packages/datasets/builder.py", line 970, in _download_and_prepare
                  self._prepare_split(split_generator, **prepare_split_kwargs)
                File "/usr/local/lib/python3.12/site-packages/datasets/builder.py", line 1702, in _prepare_split
                  for job_id, done, content in self._prepare_split_single(
                                               ^^^^^^^^^^^^^^^^^^^^^^^^^^^
                File "/usr/local/lib/python3.12/site-packages/datasets/builder.py", line 1833, in _prepare_split_single
                  raise DatasetGenerationCastError.from_cast_error(
              datasets.exceptions.DatasetGenerationCastError: An error occurred while generating the dataset
              
              All the data files must have the same columns, but at some point there are 1 new columns ({'evaluation'}) and 2 missing columns ({'questions', 'grade_level'}).
              
              This happened while the json dataset builder was generating data using
              
              hf://datasets/notefill/eduadapt/Grade_6_to_8_biology.jsonl (at revision 62d470b74abf25e3cf7fb5fac42f3c21e4ef0bc2)
              
              Please either edit the data files to have matching columns, or separate them into different configurations (see docs at https://hf.co/docs/hub/datasets-manual-configuration#multiple-configurations)
```
Need help to make the dataset viewer work? Make sure to review [how to configure the dataset viewer](https://huggingface.co/docs/hub/datasets-data-files-configuration), and [open a discussion](https://huggingface.co/datasets/notefill/eduadapt/discussions/new?title=Dataset+Viewer+issue%3A+DatasetGenerationCastError&description=The+dataset+viewer+is+not+working.%0A%0AError+details%3A%0A%0A%60%60%60%0AError+code%3A+++DatasetGenerationCastError%0AException%3A++++DatasetGenerationCastError%0AMessage%3A++++++An+error+occurred+while+generating+the+dataset%0A%0AAll+the+data+files+must+have+the+same+columns%2C+but+at+some+point+there+are+1+new+columns+%28%7B%27evaluation%27%7D%29+and+2+missing+columns+%28%7B%27questions%27%2C+%27grade_level%27%7D%29.%0A%0AThis+happened+while+the+json+dataset+builder+was+generating+data+using%0A%0Ahf%3A%2F%2Fdatasets%2Fnotefill%2Feduadapt%2FGrade_6_to_8_biology.jsonl+%28at+revision+62d470b74abf25e3cf7fb5fac42f3c21e4ef0bc2%29%0A%0APlease+either+edit+the+data+files+to+have+matching+columns%2C+or+separate+them+into+different+configurations+%28see+docs+at+https%3A%2F%2Fhf.co%2Fdocs%2Fhub%2Fdatasets-manual-configuration%23multiple-configurations%29%0ATraceback%3A++++Traceback+%28most+recent+call+last%29%3A%0A++++++++++++++++File+%22%2Fusr%2Flocal%2Flib%2Fpython3.12%2Fsite-packages%2Fdatasets%2Fbuilder.py%22%2C+line+1831%2C+in+_prepare_split_single%0A++++++++++++++++++writer.write_table%28table%29%0A++++++++++++++++File+%22%2Fusr%2Flocal%2Flib%2Fpython3.12%2Fsite-packages%2Fdatasets%2Farrow_writer.py%22%2C+line+714%0A%5B%E2%80%A6%5D%0A+++++++++++++++++%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%5E%0A++++++++++++++++File+%22%2Fusr%2Flocal%2Flib%2Fpython3.12%2Fsite-packages%2Fdatasets%2Fbuilder.py%22%2C+line+1833%2C+in+_prepare_split_single%0A++++++++++++++++++raise+DatasetGenerationCastError.from_cast_error%28%0A++++++++++++++datasets.exceptions.DatasetGenerationCastError%3A+An+error+occurred+while+generating+the+dataset%0A++++++++++++++%0A++++++++++++++All+the+data+files+must+have+the+same+columns%2C+but+at+some+point+there+are+1+new+columns+%28%7B%27evaluation%27%7D%29+and+2+missing+columns+%28%7B%27questions%27%2C+%27grade_level%27%7D%29.%0A++++++++++++++%0A++++++++++++++This+happened+while+the+json+dataset+builder+was+generating+data+using%0A++++++++++++++%0A++++++++++++++hf%3A%2F%2Fdatasets%2Fnotefill%2Feduadapt%2FGrade_6_to_8_biology.jsonl+%28at+revision+62d470b74abf25e3cf7fb5fac42f3c21e4ef0bc2%29%0A++++++++++++++%0A++++++++++++++Please+either+edit+the+data+files+to+have+matching+columns%2C+or+separate+them+into+different+configurations+%28see+docs+at+https%3A%2F%2Fhf.co%2Fdocs%2Fhub%2Fdatasets-manual-configuration%23multiple-configurations%29%0A%60%60%60%0A%0A%0Acc+%40lhoestq+%40cfahlgren1.) for direct support.

| id int64 | title string | grade\_level string | questions list | 
|---|---|---|---|
| 55,602 | Peanut | grade 1 and 2 | \[   {     "type": "qa",     "question": "What can you spread peanut butter on?",     "answer": "You can spread peanut butter on bread, toast, or crackers.",     "options": null,     "correct\_answer": null   },   {     "type": "mcq",     "question": "What is peanut butter made from?",     "answer": null,     "options": ... | 
| 30,860,614 | Mustard (condiment) | grade 1 and 2 | \[   {     "type": "qa",     "question": "What gives spicy brown mustard a speckled appearance?",     "answer": "Coarsely ground brown mustard seeds",     "options": null,     "correct\_answer": null   } \] | 
| 9,401,152 | Rice barn | grade 1 and 2 | \[   {     "type": "mcq",     "question": "What is a rice barn used for?",     "answer": null,     "options": \[       "Storing and drying rice",       "Growing rice",       "Hunting animals",       "Playing games"     \],     "correct\_answer": "Storing and drying rice"   },   {     "type": "qa",     "question": "Where we... | 
| 67,403,349 | Sailfin rubberlip | grade 1 and 2 | \[   {     "type": "qa",     "question": "Where can you see the sailfin rubberlip?",     "answer": "In some public aquariums",     "options": null,     "correct\_answer": null   } \] | 
| 22,994,627 | Pinctada albina | grade 1 and 2 | \[   {     "type": "qa",     "question": "What is the special name for the strong inner layer of an oyster's shell?",     "answer": "Mother of pearl",     "options": null,     "correct\_answer": null   } \] | 
| 25,375,870 | Vriesea costae | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of plant is Vriesea costae?",     "answer": "It is a bromeliad plant.",     "options": null,     "correct\_answer": null   } \] | 
| 10,708,943 | Pen (enclosure) | grade 1 and 2 | \[   {     "type": "qa",     "question": "What do we call a small outdoor space for horses that doesn't have a roof?",     "answer": "A small outdoor space for horses without a roof is called a pen.",     "options": null,     "correct\_answer": null   } \] | 
| 289,795 | Roux | grade 1 and 2 | \[   {     "type": "qa",     "question": "What colors can a roux be?",     "answer": "A roux can be white, blond, or brown.",     "options": null,     "correct\_answer": null   } \] | 
| 170,927 | Whooping cough | grade 1 and 2 | \[   {     "type": "qa",     "question": "How does pertussis spread from one person to another?",     "answer": "Pertussis spreads through the coughs and sneezes of an infected person.",     "options": null,     "correct\_answer": null   } \] | 
| 57,793,086 | Luperosaurus kubli | grade 1 and 2 | \[   {     "type": "qa",     "question": "Where does L. kubli move around?",     "answer": "L. kubli moves around from tree to tree.",     "options": null,     "correct\_answer": null   } \] | 
| 10,987,650 | Scaly-naped pigeon | grade 1 and 2 | \[   {     "type": "qa",     "question": "Where do the fruits and seeds come from?",     "answer": "The fruits and seeds come from trees.",     "options": null,     "correct\_answer": null   } \] | 
| 12,173,892 | Sakhalin vole | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of animal is the Sakhalin vole?",     "answer": "The Sakhalin vole is a type of rodent.",     "options": null,     "correct\_answer": null   } \] | 
| 21,761,355 | List of animal sanctuaries | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of place is the Ziwa Rhino Sanctuary?",     "answer": "It is a sanctuary for rhinos.",     "options": null,     "correct\_answer": null   } \] | 
| 21,178,333 | White-cheeked antbird | grade 1 and 2 | \[   {     "type": "qa",     "question": "What does the white-cheeked antbird eat?",     "answer": "It eats insects.",     "options": null,     "correct\_answer": null   } \] | 
| 59,880,594 | Boronia hippopalus | grade 1 and 2 | \[   {     "type": "qa",     "question": "What color are the flowers of the velvet boronia?",     "answer": "The flowers are white to pink.",     "options": null,     "correct\_answer": null   } \] | 
| 17,409,483 | Fat content of milk | grade 1 and 2 | \[   {     "type": "qa",     "question": "What is half and half made of?",     "answer": "Half and half is made of a mixture of milk and cream.",     "options": null,     "correct\_answer": null   } \] | 
| 12,443,239 | Barred antthrush | grade 1 and 2 | \[   {     "type": "mcq",     "question": "Where does the barred antthrush mostly live?",     "answer": null,     "options": \[       "In the trees",       "On the forest floor",       "In the sky",       "In the water"     \],     "correct\_answer": "On the forest floor"   },   {     "type": "qa",     "question": "What do... | 
| 10,907,996 | List of birds of the Bahamas | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of birds are oystercatchers?",     "answer": "Oystercatchers are large and noisy plover-like birds.",     "options": null,     "correct\_answer": null   } \] | 
| 4,564,952 | Blue-and-white swallow | grade 1 and 2 | \[   {     "type": "mcq",     "question": "Where does this swallow like to live?",     "answer": null,     "options": \[       "In deep oceans",       "In tall mountains",       "In open areas like farms and villages",       "In dark caves"     \],     "correct\_answer": "In open areas like farms and villages"   } \] | 
| 10,929,788 | List of birds of Eritrea | grade 1 and 2 | \[   {     "type": "mcq",     "question": "What colors are turacos and plantain eaters usually?",     "answer": null,     "options": \[       "Red and yellow",       "Blue, green, or purple",       "Black and white",       "Orange and brown"     \],     "correct\_answer": "Blue, green, or purple"   } \] | 
| 12,929,614 | Zamia prasina | grade 1 and 2 | \[   {     "type": "qa",     "question": "What is the Zamia prasina plant threatened by?",     "answer": "It is threatened by habitat loss.",     "options": null,     "correct\_answer": null   } \] | 
| 11,876,255 | Wildlife of South Africa | grade 1 and 2 | \[   {     "type": "mcq",     "question": "Which animal is a type of vulture?",     "answer": null,     "options": \[       "De Winton's golden mole",       "Riverine rabbit",       "Hooded vulture",       "White-headed vulture"     \],     "correct\_answer": "Hooded vulture"   } \] | 
| 12,708,836 | Faxonius shoupi | grade 1 and 2 | \[   {     "type": "qa",     "question": "What was the Nashville crayfish featured on in 2023?",     "answer": "A United States Postal Service Forever stamp",     "options": null,     "correct\_answer": null   } \] | 
| 10,931,406 | List of birds of Laos | grade 1 and 2 | \[   {     "type": "qa",     "question": "What do bee-eaters look like when you see them from far away?",     "answer": "They look like swallows because they have long wings and pointed bodies.",     "options": null,     "correct\_answer": null   } \] | 
| 650,079 | Blue-lined octopus | grade 1 and 2 | \[   {     "type": "qa",     "question": "What does the female octopus do with her eggs?",     "answer": "The female octopus hides her eggs under her arms and stays with them until they hatch.",     "options": null,     "correct\_answer": null   } \] | 
| 10,931,449 | List of birds of Vietnam | grade 1 and 2 | \[   {     "type": "qa",     "question": "Where do broadbills live?",     "answer": "Broadbills live in the canopies of wet forests.",     "options": null,     "correct\_answer": null   } \] | 
| 54,315,112 | Stephanomeria runcinata | grade 1 and 2 | \[   {     "type": "qa",     "question": "Where does the desert wirelettuce plant live?",     "answer": "It lives in the desert.",     "options": null,     "correct\_answer": null   } \] | 
| 26,724,406 | Conus cordigera | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of place is this marine species found in?",     "answer": "It is found in the ocean near the Philippines and Eastern Indonesia.",     "options": null,     "correct\_answer": null   } \] | 
| 12,521,917 | Bartel's flying squirrel | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of animal is the Bartel's flying squirrel?",     "answer": "It is a rodent.",     "options": null,     "correct\_answer": null   } \] | 
| 12,463,144 | Dusky-faced tanager | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of sounds do dusky-faced tanagers make all day?",     "answer": "They make sputtering notes such as chet or chet-ut.",     "options": null,     "correct\_answer": null   } \] | 
| 48,765,060 | Prostanthera prostantheroides | grade 1 and 2 | \[   {     "type": "qa",     "question": "What color are the flowers of the Prostanthera prostantheroides plant?",     "answer": "The flowers are usually white with purple spots inside the petal tube.",     "options": null,     "correct\_answer": null   } \] | 
| 4,349,940 | Kadoorie Farm and Botanic Garden | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of animals live in the Pigsties?",     "answer": "Pigs live in the Pigsties.",     "options": null,     "correct\_answer": null   } \] | 
| 72,835,660 | Atractus tamessari | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of animal is Atractus tamessari?",     "answer": "Atractus tamessari is a species of snake.",     "options": null,     "correct\_answer": null   } \] | 
| 23,324,795 | Monarda punctata | grade 1 and 2 | \[   {     "type": "qa",     "question": "What are some common names for Monarda punctata?",     "answer": "Spotted beebalm and horsemint",     "options": null,     "correct\_answer": null   } \] | 
| 9,563,283 | Sierra Madre de Oaxaca pine–oak forests | grade 1 and 2 | \[   {     "type": "mcq",     "question": "What kinds of trees can you find in pine-oak forests?",     "answer": null,     "options": \[       "Pine trees and oak trees",       "Apple trees and cherry trees",       "Maple trees and birch trees",       "Palm trees and coconut trees"     \],     "correct\_answer": "Pine tree... | 
| 49,320,417 | Eremophila jucunda | grade 1 and 2 | \[   {     "type": "qa",     "question": "What color are the flowers of the Eremophila jucunda plant?",     "answer": "The flowers are cream-coloured, lilac, or purple.",     "options": null,     "correct\_answer": null   } \] | 
| 50,904,344 | Peanut chutney | grade 1 and 2 | \[   {     "type": "qa",     "question": "What can you eat peanut chutney with?",     "answer": "Peanut chutney can be eaten with idly, dosa, rotte, and many other snack foods.",     "options": null,     "correct\_answer": null   } \] | 
| 25,377,292 | Vriesea delicatula | grade 1 and 2 | \[   {     "type": "qa",     "question": "What color might Vriesea 'Red Wings' have?",     "answer": "It might have red colors.",     "options": null,     "correct\_answer": null   } \] | 
| 12,618,210 | Oktedi rainbowfish | grade 1 and 2 | \[   {     "type": "mcq",     "question": "Where does the Oktedi rainbowfish live?",     "answer": null,     "options": \[       "In the ocean",       "In the Ok Tedi River",       "In the desert",       "In the forest"     \],     "correct\_answer": "In the Ok Tedi River"   } \] | 
| 52,760,867 | List of birds of the Republic of the Congo | grade 1 and 2 | \[   {     "type": "mcq",     "question": "What do boobies and gannets like to eat?",     "answer": null,     "options": \[       "Seeds",       "Fish",       "Fruits",       "Insects"     \],     "correct\_answer": "Fish"   },   {     "type": "qa",     "question": "Where do boobies and gannets live?",     "answer": "Boobi... | 
| 73,155,712 | Bodianus cylindriatus | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of fish is Bodianus cylindriatus?",     "answer": "It is a species of wrasse.",     "options": null,     "correct\_answer": null   } \] | 
| 40,617,782 | Achillea clavennae | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of place does this plant like?",     "answer": "It likes sunny slopes in mountain regions.",     "options": null,     "correct\_answer": null   } \] | 
| 53,708,988 | Austroagrion exclamationis | grade 1 and 2 | \[   {     "type": "qa",     "question": "Where does the northern billabongfly live?",     "answer": "It lives in streams and still water in New Guinea and northern Australia.",     "options": null,     "correct\_answer": null   } \] | 
| 75,945,219 | Malvella sherardiana | grade 1 and 2 | \[   {     "type": "qa",     "question": "What is one place where you can find Greece?",     "answer": "Greece is in Europe.",     "options": null,     "correct\_answer": null   } \] | 
| 39,571,213 | Triboniophorus sp. nov. 'Kaputar' | grade 1 and 2 | \[   {     "type": "mcq",     "question": "Where do slugs hide during the day?",     "answer": null,     "options": \[       "In the plant litter at the base of the trees",       "On the tree trunk",       "In the sky",       "In the water"     \],     "correct\_answer": "In the plant litter at the base of the trees"   } \] | 
| 12,484,932 | White-bellied spinetail | grade 1 and 2 | \[   {     "type": "qa",     "question": "Does the white-bellied spinetail live on the mainland?",     "answer": "No, it has never been seen on the mainland.",     "options": null,     "correct\_answer": null   } \] | 
| 56,468,554 | Hemitaurichthys thompsoni | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of fish is Thompson's butterflyfish?",     "answer": "It is a butterflyfish.",     "options": null,     "correct\_answer": null   } \] | 
| 519,193 | List of birds of Sri Lanka | grade 1 and 2 | \[   {     "type": "mcq",     "question": "Where do nightjars usually nest?",     "answer": null,     "options": \[       "In trees",       "On the ground",       "In caves",       "In nests in the sky"     \],     "correct\_answer": "On the ground"   } \] | 
| 43,128,487 | Cranichis muscosa | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of plant is the cypress-knee helmet orchid?",     "answer": "It is a type of orchid.",     "options": null,     "correct\_answer": null   } \] | 
| 60,832,140 | Tropidosaura montana | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of places are grassland and shrubland?",     "answer": "Grassland is a place with lots of grass, and shrubland has many small bushes.",     "options": null,     "correct\_answer": null   } \] | 
| 12,483,021 | Wallace's fairywren | grade 1 and 2 | \[   {     "type": "qa",     "question": "What do the parents do to feed the chicks?",     "answer": "Both parents feed the chicks once they hatch.",     "options": null,     "correct\_answer": null   },   {     "type": "mcq",     "question": "Where do the birds build their nests?",     "answer": null,     "options": \[  ... | 
| 427,602 | Swamp sparrow | grade 1 and 2 | \[   {     "type": "mcq",     "question": "What kind of bird is the swamp sparrow?",     "answer": null,     "options": \[       "A fish",       "A bird",       "A reptile",       "An insect"     \],     "correct\_answer": "A bird"   } \] | 
| 73,885,320 | Strawberry Expo | grade 1 and 2 | \[   {     "type": "qa",     "question": "What do farmers and producers show at the Strawberry Expo?",     "answer": "They show strawberries and strawberry products.",     "options": null,     "correct\_answer": null   } \] | 
| 12,428,144 | Madagascar starling | grade 1 and 2 | \[   {     "type": "mcq",     "question": "Where does the Madagascar Starling like to live?",     "answer": null,     "options": \[       "In the ocean",       "In the desert",       "In humid and wooded areas",       "In the sky"     \],     "correct\_answer": "In humid and wooded areas"   } \] | 
| 36,576,466 | Gehyra georgpotthasti | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of gecko is Gehyra georgpotthasti?",     "answer": "It is a web-toed gecko.",     "options": null,     "correct\_answer": null   } \] | 
| 47,262,200 | Cheilopogon nigricans | grade 1 and 2 | \[   {     "type": "qa",     "question": "Can you name one place where the blacksail flyingfish lives?",     "answer": "The blacksail flyingfish can live in places like Brazil, South Africa, or Japan.",     "options": null,     "correct\_answer": null   } \] | 
| 10,928,744 | List of birds of Sierra Leone | grade 1 and 2 | \[   {     "type": "qa",     "question": "How do flamingos use their beaks?",     "answer": "Flamingos use their beaks upside-down to filter mud and silt from their food.",     "options": null,     "correct\_answer": null   },   {     "type": "mcq",     "question": "What color is the ring around the eyes of many white-ey... | 
| 22,005,842 | Working rat | grade 1 and 2 | \[   {     "type": "qa",     "question": "What do people use the string for after the rat carries it?",     "answer": "People use the string to pull the computer link cable through.",     "options": null,     "correct\_answer": null   } \] | 
| 57,796,462 | Fuchsia apetala | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of plant is Fuchsia apetala?",     "answer": "It is a small shrub or vine.",     "options": null,     "correct\_answer": null   } \] | 
| 47,753,437 | Bidyanus welchi | grade 1 and 2 | \[   {     "type": "qa",     "question": "Where does the Bidyanus welchi live?",     "answer": "It lives in freshwater in Australia.",     "options": null,     "correct\_answer": null   } \] | 
| 10,928,597 | List of birds of Senegal | grade 1 and 2 | \[   {     "type": "qa",     "question": "Where do wattle-eyes live?",     "answer": "Wattle-eyes live in the African tropics.",     "options": null,     "correct\_answer": null   } \] | 
| 12,873,551 | Syzygium kiahii | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of plant is Syzygium kiahii?",     "answer": "It is a tree.",     "options": null,     "correct\_answer": null   } \] | 
| 528,411 | List of birds of the Maldives | grade 1 and 2 | \[   {     "type": "qa",     "question": "Where do starlings like to live?",     "answer": "Starlings like to live in open country.",     "options": null,     "correct\_answer": null   } \] | 
| 21,513,547 | 1830 in paleontology | grade 1 and 2 | \[   {     "type": "qa",     "question": "What is the list about?",     "answer": "The list is about dinosaur names.",     "options": null,     "correct\_answer": null   } \] | 
| 164,491 | Cucumber | grade 1 and 2 | \[   {     "type": "qa",     "question": "What are burpless cucumbers known for being easy to digest?",     "answer": "Burpless cucumbers are known for being easy to digest and having a pleasant taste.",     "options": null,     "correct\_answer": null   } \] | 
| 2,603,718 | Pale-vented pigeon | grade 1 and 2 | \[   {     "type": "mcq",     "question": "Where does the pale-vented pigeon like to live?",     "answer": null,     "options": \[       "In the desert",       "In the ocean",       "At forest edges and riverbanks",       "In tall mountains"     \],     "correct\_answer": "At forest edges and riverbanks"   } \] | 
| 12,516,030 | Silky cuscus | grade 1 and 2 | \[   {     "type": "qa",     "question": "What is the silky cuscus?",     "answer": "The silky cuscus is a type of marsupial.",     "options": null,     "correct\_answer": null   } \] | 
| 4,305,777 | List of birds of South Africa | grade 1 and 2 | \[   {     "type": "mcq",     "question": "What color is the ring around the eyes of many white-eye birds?",     "answer": null,     "options": \[       "Green",       "Blue",       "White",       "Yellow"     \],     "correct\_answer": "White"   } \] | 
| 616,960 | Watering can | grade 1 and 2 | \[   {     "type": "qa",     "question": "What is the shower head end of a watering can called?",     "answer": "It is called a rose, rose head, rosette, or sprinkler head.",     "options": null,     "correct\_answer": null   } \] | 
| 19,422,851 | Leptobrachella baluensis | grade 1 and 2 | \[   {     "type": "qa",     "question": "How do the tadpoles move?",     "answer": "The tadpoles move in a characteristic, undulating fashion.",     "options": null,     "correct\_answer": null   } \] | 
| 430,696 | Eyebrow | grade 1 and 2 | \[   {     "type": "qa",     "question": "What do eyebrows help prevent from falling into your eyes?",     "answer": "Eyebrows help prevent sweat, water, and other debris from falling into your eyes.",     "options": null,     "correct\_answer": null   } \] | 
| 69,980,853 | Socotran pipistrelle | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of place does this plant like to live in?",     "answer": "It likes to live in a dry, shrubby area.",     "options": null,     "correct\_answer": null   } \] | 
| 12,385,063 | Greenhouse frog | grade 1 and 2 | \[   {     "type": "qa",     "question": "Where does the greenhouse frog like to live?",     "answer": "The greenhouse frog likes to live in moist leaf litter, often near human homes.",     "options": null,     "correct\_answer": null   } \] | 
| 14,699,571 | Arctostaphylos viscida | grade 1 and 2 | \[   {     "type": "qa",     "question": "Where did the Miwok people live?",     "answer": "Northern California",     "options": null,     "correct\_answer": null   } \] | 
| 63,071,997 | Biodiversity Heritage Site | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kinds of living things can you find in the Koraput forest?",     "answer": "You can find plants, animals, trees, shrubs, herbs, and medicinal plants.",     "options": null,     "correct\_answer": null   } \] | 
| 52,627,022 | Balanites rotundifolia | grade 1 and 2 | \[   {     "type": "qa",     "question": "Where do animals get fodder from in very dry areas?",     "answer": "Animals get fodder from the leaves and shoots.",     "options": null,     "correct\_answer": null   } \] | 
| 24,114,707 | Two-spot lizardfish | grade 1 and 2 | \[   {     "type": "qa",     "question": "What is the name of the fish?",     "answer": "The two-spot lizardfish",     "options": null,     "correct\_answer": null   } \] | 
| 187,637 | List of individual dogs | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of dog is Tickle Em Jock?",     "answer": "Tickle Em Jock is a Scottish Terrier.",     "options": null,     "correct\_answer": null   } \] | 
| 55,762,128 | Rasbora truncata | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of fish is Rasbora truncata?",     "answer": "It is a ray-finned fish.",     "options": null,     "correct\_answer": null   } \] | 
| 38,075,999 | Ficus sur | grade 1 and 2 | \[   {     "type": "qa",     "question": "What do some people think about fig trees in East Africa?",     "answer": "Some people think fig trees are special and treat them like sacred shrines.",     "options": null,     "correct\_answer": null   } \] | 
| 12,668,951 | Marsh rabbit | grade 1 and 2 | \[   {     "type": "qa",     "question": "What makes the marsh rabbit different from the eastern cottontail?",     "answer": "The marsh rabbit has smaller ears, legs, and tail.",     "options": null,     "correct\_answer": null   } \] | 
| 12,539,349 | Pemba flying fox | grade 1 and 2 | \[   {     "type": "qa",     "question": "What is the name of the flying fox species that lives on the island of Pemba?",     "answer": "The Pemba flying fox",     "options": null,     "correct\_answer": null   } \] | 
| 32,029,955 | Johan Laurentz Jensen | grade 1 and 2 | \[   {     "type": "qa",     "question": "What does the painting 'En vase med blomster' show?",     "answer": "It shows flowers in a vase.",     "options": null,     "correct\_answer": null   } \] | 
| 77,437,588 | Jungle Mahal Zoological Park | grade 1 and 2 | \[   {     "type": "qa",     "question": "What is the name of the turtle that has a star on its back?",     "answer": "Indian star tortoise",     "options": null,     "correct\_answer": null   } \] | 
| 68,077,212 | Anolis jubar | grade 1 and 2 | \[   {     "type": "qa",     "question": "What is another name for the Cuban coast anole?",     "answer": "Cubitas anole",     "options": null,     "correct\_answer": null   } \] | 
| 44,545,799 | Agyneta castanea | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of spider is Agyneta castanea?",     "answer": "It is a sheet weaver spider.",     "options": null,     "correct\_answer": null   } \] | 
| 18,936,799 | Sumatran serow | grade 1 and 2 | \[   {     "type": "qa",     "question": "Does a serow like to be with lots of other serows all the time?",     "answer": "No, a serow is usually alone but sometimes can be seen with a few others.",     "options": null,     "correct\_answer": null   } \] | 
| 12,175,167 | Brush mouse | grade 1 and 2 | \[   {     "type": "qa",     "question": "What special feature does the brush mouse have at the end of its tail?",     "answer": "A brush-like tuft of hair",     "options": null,     "correct\_answer": null   } \] | 
| 70,115,267 | Cryptocoryne parva | grade 1 and 2 | \[   {     "type": "qa",     "question": "How big can the Cryptocoryne parva plant grow?",     "answer": "It can grow between 5 - 8 cm.",     "options": null,     "correct\_answer": null   } \] | 
| 15,431,763 | Common wood-nymph | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of places does the common wood-nymph like to live in?",     "answer": "The common wood-nymph likes to live in open woodlands, woodland edges, fields, pastures, wet meadows, prairies, salt marshes, and savannas.",     "options": null,     "correct\_answer": null   } \] | 
| 34,488,107 | Chicago Wilderness Alliance | grade 1 and 2 | \[   {     "type": "mcq",     "question": "What does the Leave No Child Inside Initiative help children do?",     "answer": null,     "options": \[       "Play video games",       "Explore nature and learn about camping",       "Watch movies",       "Read books"     \],     "correct\_answer": "Explore nature and learn abou... | 
| 25,880,921 | Goldie barb | grade 1 and 2 | \[   {     "type": "qa",     "question": "Where do footnotes usually appear?",     "answer": "At the bottom of a page",     "options": null,     "correct\_answer": null   } \] | 
| 12,924,199 | Vatica chinensis | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of tree is Vatica chinensis?",     "answer": "It is a flowering tree.",     "options": null,     "correct\_answer": null   } \] | 
| 43,733,130 | List of countries by meat consumption | grade 1 and 2 | \[   {     "type": "mcq",     "question": "What is meat?",     "answer": null,     "options": \[       "Animal flesh that is eaten as food",       "A type of vegetable",       "A kind of fruit",       "A type of candy"     \],     "correct\_answer": "Animal flesh that is eaten as food"   } \] | 
| 48,550,970 | Conus paschalli | grade 1 and 2 | \[   {     "type": "mcq",     "question": "Where does this marine species of cone snail live?",     "answer": null,     "options": \[       "In the desert",       "In the mountains",       "In the Caribbean Sea",       "In the forest"     \],     "correct\_answer": "In the Caribbean Sea"   } \] | 
| 20,657,120 | Bouteloua trifida | grade 1 and 2 | \[   {     "type": "qa",     "question": "What color are the spikelets on the red grama grass?",     "answer": "The spikelets are reddish purple in color.",     "options": null,     "correct\_answer": null   } \] | 
| 5,503,065 | Pamonha | grade 1 and 2 | \[   {     "type": "qa",     "question": "What is pamonha made from?",     "answer": "Pamonha is made from sweet corn whisked in coconut milk.",     "options": null,     "correct\_answer": null   } \] | 
| 10,418,268 | List of birds of Bulgaria | grade 1 and 2 | \[   {     "type": "mcq",     "question": "What do wrens like to eat?",     "answer": null,     "options": \[       "Fruits",       "Seeds",       "Insects",       "Nuts"     \],     "correct\_answer": "Insects"   } \] | 
| 27,390,931 | Pachymelania fusca | grade 1 and 2 | \[   {     "type": "qa",     "question": "What kind of animal is Pachymelania fusca?",     "answer": "It is a freshwater snail.",     "options": null,     "correct\_answer": null   } \] | 
| 12,904,676 | Passiflora eggersii | grade 1 and 2 | \[   {     "type": "qa",     "question": "What family does Passiflora eggersii belong to?",     "answer": "It belongs to the Passifloraceae family.",     "options": null,     "correct\_answer": null   } \] | 

# 
		
	
	
		EduAdapt: Grade-Level Adaptive Science Education Dataset

## 
		
	
	
		Dataset Description

### 
		
	
	
		Dataset Summary

EduAdapt is a comprehensive educational dataset designed for adaptive learning systems and K-12 science education. The dataset contains question-answer pairs and multiple-choice questions organized by grade level (Grades 1-12) across various scientific disciplines including biology, chemistry, physics, computer science, ecology, medicine, geography, geology, and metrology.

This dataset is particularly useful for:

- Building adaptive learning systems that adjust content difficulty based on student grade level
- Training question-answering models for educational applications
- Developing assessment tools for K-12 science education
- Research in educational AI and personalized learning

### 
		
	
	
		Supported Tasks

- **Question Answering (QA)**: Open-ended questions with natural language answers
- **Multiple Choice Questions (MCQ)**: Questions with four options and one correct answer
- **Educational Assessment**: Grade-appropriate content evaluation
- **Adaptive Learning**: Scaffolded learning across different grade levels

### 
		
	
	
		Languages

The dataset is in English (en).

## 
		
	
	
		Dataset Structure

### 
		
	
	
		Data Instances

Each instance in the dataset contains:

```json
{
  "id": 55602,
  "title": "Peanut",
  "grade_level": "grade 1 and 2",
  "questions": [
    {
      "type": "qa",
      "question": "What can you spread peanut butter on?",
      "answer": "You can spread peanut butter on bread, toast, or crackers."
    },
    {
      "type": "mcq",
      "question": "What is peanut butter made from?",
      "options": [
        "Ground dry roasted peanuts",
        "Fresh peanuts",
        "Peanut oil",
        "Peanut shells"
      ],
      "correct_answer": "Ground dry roasted peanuts"
    }
  ]
}
```
### 
		
	
	
		Data Fields

- `id`: Unique identifier for the topic/article
- `title`: Title of the educational topic
- `grade_level`: Target grade level (e.g., "grade 1 and 2", "grade 3 to 5", "grade 6 to 8", "grade 9 to 12")
- `questions`: List of questions associated with the topic
  - `type`: Question type ("qa" for question-answer or "mcq" for multiple choice)
  - `question`: The question text
  - `answer`: The answer text (for QA type)
  - `options`: List of four answer options (for MCQ type)
  - `correct_answer`: The correct answer from options (for MCQ type)

### 
		
	
	
		Data Splits

The dataset is organized into 29 JSONL files structured by grade level and subject:

#### 
		
	
	
		Grade Levels

- **Grades 1-2**: Elementary (ages 6-8)
- **Grades 3-5**: Upper Elementary (ages 8-11)
- **Grades 6-8**: Middle School (ages 11-14)
- **Grades 9-12**: High School (ages 14-18)

#### 
		
	
	
		Subjects

- Biology
- Chemistry
- Physics
- Computer Science
- Ecology
- Medicine
- Geography (Grades 6-12)
- Geology (Grades 6-12)
- Metrology (Grades 6-12)

### 
		
	
	
		Dataset Files

| Grade Level | Subjects | 
|---|---|
| Grade 1-2 | biology, chemistry, computer\_science, ecology, medicine, physics | 
| Grade 3-5 | biology, chemistry, computer\_science, ecology, medicine, physics | 
| Grade 6-8 | biology, chemistry, computer\_science, ecology, geography, geology, medicine, metrology, physics | 
| Grade 9-12 | biology, chemistry, computer\_science, ecology, geography, geology, medicine, metrology, physics | 

## 
		
	
	
		Dataset Creation

### 
		
	
	
		Source Data

The dataset appears to be derived from educational content, with questions and answers designed to align with appropriate grade-level standards and scientific concepts.

### 
		
	
	
		Curation Rationale

This dataset was created to support:

1. **Adaptive Learning Systems**: Enable educational platforms to provide grade-appropriate content
2. **Progressive Learning**: Allow students to build knowledge across grade levels on the same topics
3. **Comprehensive Science Coverage**: Provide diverse scientific content across multiple disciplines
4. **Assessment Development**: Support creation of educational assessments and quizzes

### 
		
	
	
		Annotations

Questions are categorized by:

- Grade level appropriateness
- Subject domain
- Question type (QA vs MCQ)

## 
		
	
	
		Considerations for Using the Data

### 
		
	
	
		Recommended Uses

- Training question-answering models for educational applications
- Building adaptive learning systems
- Developing educational chatbots and tutoring systems
- Creating automated assessment tools
- Research in educational AI and learning analytics

### 
		
	
	
		Limitations

- Content difficulty may vary within grade level bands
- Dataset may not cover all topics in standard K-12 science curricula
- Cultural and regional differences in educational standards are not explicitly addressed
- Questions may require updates to reflect current scientific understanding

### 
		
	
	
		Educational Context

The dataset is designed with grade-level progression in mind:

- **Grades 1-2**: Basic concepts, simple vocabulary, concrete examples
- **Grades 3-5**: Intermediate concepts, expanding vocabulary, cause-effect relationships
- **Grades 6-8**: Complex topics, scientific terminology, analytical thinking
- **Grades 9-12**: Advanced concepts, specialized knowledge, critical analysis

## 
		
	
	
		Additional Information

### 
		
	
	
		Dataset Curators

\[Add dataset curator information\]

### 
		
	
	
		Licensing Information

This dataset is released under the Creative Commons Attribution 4.0 International (CC BY 4.0) license.

### 
		
	
	
		Citation Information

```bibtex
@dataset{eduadapt2025,
  title={EduAdapt: Grade-Level Adaptive Science Education Dataset},
  author={Notefill},
  year={2025},
  publisher={Hugging Face},
  howpublished={\url{https://huggingface.co/datasets/notefill/eduadapt}}
}
```
### 
		
	
	
		Contributions

\[Add contribution guidelines if applicable\]

## 
		
	
	
		Usage Example

```python
from datasets import load_dataset
# Load the entire dataset
dataset = load_dataset("notefill/eduadapt")
# Or load specific grade level and subject
from datasets import Dataset
import json
# Load specific file
data = []
with open("Grade_1_and_2_biology.jsonl", "r") as f:
    for line in f:
        data.append(json.loads(line))
# Process questions
for item in data:
    print(f"Topic: {item['title']}")
    for question in item['questions']:
        if question['type'] == 'qa':
            print(f"Q: {question['question']}")
            print(f"A: {question['answer']}")
        elif question['type'] == 'mcq':
            print(f"Q: {question['question']}")
            print(f"Options: {', '.join(question['options'])}")
            print(f"Correct: {question['correct_answer']}")
```
## 
		
	
	
		Contact

\[Add contact information for questions or feedback\]

- Downloads last month
  738
