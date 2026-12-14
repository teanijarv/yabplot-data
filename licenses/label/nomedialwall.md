# fs_LR 32k cortex mask (no medial wall)

Source: `tpl-fsLR_den-32k_hemi-?_desc-nomedialwall_dparc.label.gii` from the neuromaps fsLR 32k
atlas (OSF project 4mw3a, file 60b684b53a6df1021bd4df2d, `fsLR32k.tar.gz`), an older copy of
TemplateFlow's tpl-fsLR, which takes it from the HCP Pipelines (global/templates/
standard_mesh_atlases). Renamed to `fs_LR.32k.?.desc-nomedialwall_dparc.label.gii`; content
unchanged. 1 = cortex, 0 = medial wall.

Licence: HCP Pipelines licence, as given by TemplateFlow for tpl-fsLR (below).

Cite: Van Essen, D.C., Glasser, M.F., Dierker, D.L., Harwell, J., Coalson, T. Parcellations and
hemispheric asymmetries of human cerebral cortex analyzed on surface-based atlases. Cereb Cortex
22, 2241-2262 (2012). https://doi.org/10.1093/cercor/bhr291

Markello, R.D., Hansen, J.Y., Liu, Z.Q., et al. neuromaps: structural and functional
interpretation of brain maps. Nat Methods 19, 1472-1479 (2022).
https://doi.org/10.1038/s41592-022-01625-w

---

SPDX-License-Identifier: LicenseRef-HCPpipelines

# HCP Pipelines

## License (except for files/folders mentioned below in ["Other licenses"](#other-licenses)

Human Connectome Project [Pipelines][Pipelines] = THIS SOFTWARE

Copyright (c) 2011-2021 [The Human Connectome Project][HCP] and [The Connectome Coordination Facility][CCF]

Redistribution and use in source and binary forms, with or without modification,
is permitted provided that the following conditions are met:

* Redistributions of source code must retain the above copyright notice, 
  this list of conditions, and the following disclaimer.

* Redistributions in binary form must reproduce the above copyright notice,
  this list of conditions, and the following disclaimer in the documentation
  and/or other materials provided with the distribution.

* The names of Washington University in St. Louis, the University of Minnesota,
  Oxford University, the Human Connectome Project (or HCP), or any contributors
  to this software may *not* be used to endorse or promote products derived
  from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS 
"AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, 
THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE 
ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
(INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS
OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY 
THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING 
NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, 
EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

<!-- References -->

[HCP]: https://www.humanconnectome.org
[Pipelines]: https://github.com/Washington-University/HCPpipelines
[CCF]: https://www.humanconnectome.org

## Other licenses

`global/matlab/@gifti` is copyright Guillaume Flandin, released under GPL v2+, see `global/matlab/@gifti/gifti-1.6/LICENCE`

`global/matlab/cifti-matlab/@xmltreemod` is copyright Guillaume Flandin, released under LGPL v3+, see `global/matlab/cifti-matlab/@xmltreemod/LICENSE`

`global/matlab/cifti-matlab/private/read_nifti2_hdr.m` is adapted from a file from ft_cifti, and is additionally copyright Robert Oostenveld, released under either BSD 2-clause or GPL v3+, see `global/matlab/cifti-matlab/LICENSE`

`global/fsl/etc/matlab` is copyright The University of Oxford, released under BSD 2-clause, see `global/fsl/etc/matlab/LICENSE`

`tICA/scripts/FastICA_25` is copyright Aalto University, released under GPL v2, see `tICA/scripts/FastICA_25/LICENSE`

`tICA/scripts/icasso122` is copyright Juha Vesanto, Johan Himberg and the SOM toolbox programming team, released under GPL v2+, see `tICA/scripts/icasso122/README_license.txt`

Compiled matlab binaries are released under some combination of these licenses, with some or all of the above copyright holders, as some of these matlab source files are compiled into them.

