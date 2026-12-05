"""Run DeepVecFont-v2's few-shot test on the CPU for one prepared font.

    python3 dvf_run.py <DVF_REPO> <checkpoint.ckpt> <data_root> <work_dir> [ref ids] [n_samples]

<data_root> is what dvf_prepare.py wrote. The repository's test script is used as it is; only CUDA is
switched off (.cuda() becomes a no-op and the checkpoint is loaded onto the CPU). Reference ids index
A-Z a-z from 0; the default, 7,14,17,18, is H O R S: capitals only, so the lower case is generated from
the capitals alone. Results go under <work_dir>/experiments/dvf_base_exp_eng_main_model/results/0000/.
"""
import os, sys
import torch

dvf, ckpt, data_root, work = sys.argv[1:5]
refs = sys.argv[5] if len(sys.argv) > 5 else '7,14,17,18'
n_samples = sys.argv[6] if len(sys.argv) > 6 else '5'

torch.Tensor.cuda = lambda self, *a, **k: self
torch.nn.Module.cuda = lambda self, *a, **k: self
_load = torch.load
torch.load = lambda f, *a, **k: _load(f, map_location='cpu', weights_only=False)

exp = os.path.join(work, 'experiments', 'dvf_base_exp_eng_main_model')
os.makedirs(os.path.join(exp, 'checkpoints'), exist_ok=True)
os.makedirs(os.path.join(exp, 'results'), exist_ok=True)
link = os.path.join(exp, 'checkpoints', os.path.basename(ckpt))
if not os.path.exists(link):
    os.symlink(os.path.abspath(ckpt), link)

sys.path.insert(0, dvf)
os.chdir(work)
sys.argv = ['test_few_shot.py', '--mode', 'test', '--name_exp', 'dvf_base_exp_eng', '--model_name', 'main_model',
            '--batch_size', '1', '--n_samples', n_samples, '--name_ckpt', os.path.basename(ckpt),
            '--ref_char_ids', refs, '--data_root', os.path.abspath(data_root)]
import test_few_shot
test_few_shot.main()
