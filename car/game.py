"""How each car drives in the game: its weight and engine, and how soft it stands on its springs. Rates are common figures for cars of the kind.
mass kg, cog_h m, power kW, torque Nm; vmax m/s (the game's own top speed); cda drag area m2; bump and droop: the wheel's way up and down, m;
ride: the body's own swing (rad/s); damp: how fast it dies (1 = no swing); pitch, roll: lean per m/s2 of braking or cornering (rad); grip: the tyres'."""
_ = dict(vmax=40, final_drive=4.06, gears=[3.55, 2.05, 1.38, 1.03, .84, .70], drive='fwd', bump=.026, droop=.07, grip=1.0)
GAME = dict(
    hatch=dict(_, mass=1250, cog_h=.54, power_kw=90, torque_nm=200, cda=.66, ride=10.5, damp=.69, pitch=.0032, roll=.0042),
    city=dict(_, mass=958, cog_h=.55, power_kw=62, torque_nm=122, final_drive=4.40, vmax=36, cda=.64, ride=11, damp=.64, pitch=.0038, roll=.0052),
    sedan=dict(_, mass=1340, cog_h=.53, power_kw=97, torque_nm=172, cda=.60, ride=9.6, damp=.69, pitch=.0033, roll=.0043),
    wagon=dict(_, mass=1400, cog_h=.54, power_kw=97, torque_nm=172, cda=.64, ride=9.4, damp=.69, pitch=.0033, roll=.0045),
    cross=dict(_, mass=1410, cog_h=.62, power_kw=110, torque_nm=210, cda=.78, ride=9.6, damp=.66, pitch=.0040, roll=.0055, bump=.028),
    suv=dict(_, mass=2286, cog_h=.74, power_kw=150, torque_nm=480, drive='awd', final_drive=3.31, gears=[4.70, 2.80, 1.86, 1.46, 1.22, 1.0, .82, .69], cda=1.12, ride=7.4, damp=.62, pitch=.0052, roll=.0076, bump=.034, droop=.12, grip=.95),
    pickup=dict(_, mass=2100, cog_h=.72, power_kw=110, torque_nm=400, drive='rwd', final_drive=3.58, gears=[3.60, 2.09, 1.49, 1.0, .69, .58], cda=1.08, ride=8.6, damp=.62, pitch=.0046, roll=.0066, bump=.034, droop=.13, grip=.92),
    van=dict(_, mass=1870, cog_h=.76, power_kw=100, torque_nm=330, drive='rwd', final_drive=3.45, gears=[4.38, 2.86, 1.92, 1.37, 1.0, .82, .73], vmax=38, cda=1.06, ride=8.0, damp=.62, pitch=.0048, roll=.0078, bump=.034, droop=.09, grip=.93),
    coupe=dict(_, mass=1600, cog_h=.47, power_kw=190, torque_nm=400, drive='rwd', final_drive=2.81, gears=[5.25, 3.36, 2.17, 1.72, 1.32, 1.0, .82, .64], vmax=50, cda=.58, ride=13, damp=.80, pitch=.0020, roll=.0024, bump=.018, droop=.05, grip=1.12),
)
