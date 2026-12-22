# skin + eyes, lashes, teeth, hair, side by side
$BP skin.py $1 2>&1 | tail -3 & $BP grow.py eyes lashes mouth 2>&1 | tail -6 & $BP grow.py hair 2>&1 | tail -4; wait
