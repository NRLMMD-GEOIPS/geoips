# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Backus Gilbert Interpolation for SSMIS."""

# python libraries
import os
import logging

# installed libraries
import numpy as np

interface = None

LOG = logging.getLogger(__name__)

coef_dir = os.path.join(
    os.environ["GEOIPS_PACKAGES_DIR"],
    "geoips/geoips/plugins/classes/readers/utils/ancil/",
)
if not os.path.isdir(coef_dir):
    raise ValueError("No BG Coef Ancil dir found in path: {}".format(coef_dir))

letter_ord = [
    "A",
    "B",
    "C",
    "D",
    "E",
    "F",
    "G",
    "H",
    "I",
    "J",
    "K",
    "L",
    "M",
    "N",
    "P",
]

ssmis_coef_dict = {
    "BT91": "SSMIS_91_BGPIX",
    "BT37": "SSMIS_37_BGPIX",
}


def read_dat_files(dat_filename, coef_basepath=coef_dir):
    """Open coeficient file and commit to array."""
    bg_fname = coef_basepath + dat_filename
    if not os.path.exists(bg_fname):
        raise NameError("BG Coef file not found: {}".format(bg_fname))

    with open(coef_basepath + dat_filename, "r") as df:
        df_list = df.readlines()

    df_arr = []
    for i in range(len(df_list[::10]) - 1):
        ix = (i * 10) + 2
        iy = (i * 10) + 11
        sub_dlist = df_list[ix:iy]
        df_arr.append(
            np.asarray(
                [sub_dlist[ix + 2][:-2].split(" ")[1:] for ix in range(7)],
                dtype="float",
            )
        )

    return np.asarray(df_arr)


def gen_geos(delp_coef, lats, lons):
    """Generate new lats based upon coeficents.

    Input
    -----
    delp_coef: list, (2) coeficients to apply to shift matrix
    lats: (2,2) shape
    lons: (2,2) shape
    """
    acoef = (
        (1 - delp_coef[0]) * (1 - delp_coef[1]),
        (delp_coef[0] * (1 - delp_coef[1])),
        ((1 - delp_coef[0]) * delp_coef[1]),
        delp_coef[0] * delp_coef[1],
    )
    # need to apply along axis
    mul_lats = [m * r for m, r in zip(acoef, lats)]
    mul_lons = [m * r for m, r in zip(acoef, lons)]
    alat_bg = np.nansum(mul_lats, axis=0)
    alon_bg = np.nansum(mul_lons, axis=0)
    return alat_bg, alon_bg


def interp_bg(temp_pol, lat, lon, chan, data_flag=None):
    """Core BG interpolation function."""
    nscan, npix = temp_pol.shape
    LOG.info("Starting SSMIS Backus-Gilbert interpolation.")
    # changes per instrument
    new_scan = 4 * (nscan - 6)
    new_pix = 4 * (npix - 6)

    new_temp = np.full((new_scan, new_pix), np.nan)
    new_lat = np.full((new_scan, new_pix), np.nan)
    new_lon = np.full((new_scan, new_pix), np.nan)
    dat_prefix = ssmis_coef_dict.get(chan)

    if dat_prefix is None:
        # return the regular channels
        return temp_pol, lat, lon
    if data_flag is not None:
        # flag all the data
        # 1/True: bad data
        # 0/False: good data
        lat = np.where(data_flag, np.nan, lat)
        lon = np.where(data_flag, np.nan, lon)
        temp_pol = np.where(data_flag, np.nan, temp_pol)

    mscan = -1
    for ms in range(3, nscan - 3):
        mscan += 1
        ltr_idx = 0
        flip_flag = False

        new_temp[mscan, ::4] = temp_pol[ms, 3 : npix - 3]
        new_lat[mscan, ::4] = lat[ms, 3 : npix - 3]
        new_lon[mscan, ::4] = lon[ms, 3 : npix - 3]

        if np.any(np.logical_or(lon[ms] > 175, lon[ms] < -175)) or np.any(
            np.logical_or(lon[ms + 1] > 175, lon[ms + 1] < -175)
        ):
            lon[ms] = lon[ms] % 360
            lon[ms + 1] = lon[ms + 1] % 360
            flip_flag = True
        # BG A coef
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.25, 0], tmp_lat, tmp_lon)

        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        temp_pol_window = np.lib.stride_tricks.sliding_window_view(
            temp_pol[ms - 3 : ms + 4], (7), axis=1
        ).swapaxes(0, 1)
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, 1::4] = temp_bg
        new_lat[mscan, 1::4] = alat_bg
        new_lon[mscan, 1::4] = alon_bg

        # BG: B
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.5, 0], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )
        new_temp[mscan, 2::4] = temp_bg
        new_lat[mscan, 2::4] = alat_bg
        new_lon[mscan, 2::4] = alon_bg

        # BG: C
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.75, 0], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        # give a view of NPIX, 7,7
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, 3::4] = temp_bg
        new_lat[mscan, 3::4] = alat_bg
        new_lon[mscan, 3::4] = alon_bg

        # BG: D
        # new mscan for DEFG
        mscan += 1
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0, 0.25], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        # give a view of NPIX, 7,7
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, ::4] = temp_bg
        new_lat[mscan, ::4] = alat_bg
        new_lon[mscan, ::4] = alon_bg

        # BG: E
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.25, 0.25], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        # give a view of NPIX, 7,7
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, 1::4] = temp_bg
        new_lat[mscan, 1::4] = alat_bg
        new_lon[mscan, 1::4] = alon_bg

        # BG: F
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.5, 0.25], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        # give a view of NPIX, 7,7
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, 2::4] = temp_bg
        new_lat[mscan, 2::4] = alat_bg
        new_lon[mscan, 2::4] = alon_bg

        # BG: G
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.75, 0.25], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        # give a view of NPIX, 7,7
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, 3::4] = temp_bg
        new_lat[mscan, 3::4] = alat_bg
        new_lon[mscan, 3::4] = alon_bg

        # new mscan for HIJK
        mscan += 1
        # BG: H
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.0, 0.5], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        # give a view of NPIX, 7,7
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, ::4] = temp_bg
        new_lat[mscan, ::4] = alat_bg
        new_lon[mscan, ::4] = alon_bg

        # BG: I
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.25, 0.5], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        # give a view of NPIX, 7,7
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, 1::4] = temp_bg
        new_lat[mscan, 1::4] = alat_bg
        new_lon[mscan, 1::4] = alon_bg

        # BG: J
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.5, 0.5], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        # give a view of NPIX, 7,7
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, 2::4] = temp_bg
        new_lat[mscan, 2::4] = alat_bg
        new_lon[mscan, 2::4] = alon_bg

        # BG: K
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.75, 0.5], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        # give a view of NPIX, 7,7
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, 3::4] = temp_bg
        new_lat[mscan, 3::4] = alat_bg
        new_lon[mscan, 3::4] = alon_bg

        # new mscan for LMNP
        mscan += 1
        # BG: L
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.0, 0.75], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        # give a view of NPIX, 7,7
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, ::4] = temp_bg
        new_lat[mscan, ::4] = alat_bg
        new_lon[mscan, ::4] = alon_bg

        # BG: M
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.25, 0.75], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        # give a view of NPIX, 7,7
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, 1::4] = temp_bg
        new_lat[mscan, 1::4] = alat_bg
        new_lon[mscan, 1::4] = alon_bg

        # BG: N
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.5, 0.75], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        # give a view of NPIX, 7,7
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, 2::4] = temp_bg
        new_lat[mscan, 2::4] = alat_bg
        new_lon[mscan, 2::4] = alon_bg

        # BG: P
        tmp_lat = (
            lat[ms, 3 : npix - 3],
            lat[ms, 4 : npix - 2],
            lat[ms + 1, 3 : npix - 3],
            lat[ms + 1, 4 : npix - 2],
        )
        tmp_lon = (
            lon[ms, 3 : npix - 3],
            lon[ms, 4 : npix - 2],
            lon[ms + 1, 3 : npix - 3],
            lon[ms + 1, 4 : npix - 2],
        )
        alat_bg, alon_bg = gen_geos([0.75, 0.75], tmp_lat, tmp_lon)
        ltr_idx += 1
        dat_fname = dat_prefix + "_{}.DAT".format(letter_ord[ltr_idx])
        bg_coef = read_dat_files(dat_fname)
        # give a view of NPIX, 7,7
        temp_bg = np.nansum(
            bg_coef * np.flip(temp_pol_window, axis=(1, 2)), axis=(1, 2)
        )

        new_temp[mscan, 3::4] = temp_bg
        new_lat[mscan, 3::4] = alat_bg
        new_lon[mscan, 3::4] = alon_bg

        if flip_flag:
            # convert back so future interpolation isn't munged
            lon[ms] = (lon[ms] + 180) % 360 - 180
            lon[ms + 1] = (lon[ms + 1] + 180) % 360 - 180
            new_lon = (new_lon + 180) % 360 - 180

    return new_temp, new_lat, new_lon
