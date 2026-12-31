#!/bin/zsh
# the chosen takes, by the name the film uses
cd ${0:h}
while read name take; do [ -f output-takes/$take.png ] && cp output-takes/$take.png output-designs/$name.png; done <<X
im im-2
in in-1
clock clockwork-2
op control-op-3
tight tight-1
tightb tight-2
locked locked-3
padlock padlock-1
control control-2
bars bars-1
could could-2
dont dont-3
this this-3
you you-1
younear you-2
whos whos-1
whosb whos-2
why why-1
stopit stopit-1
X
