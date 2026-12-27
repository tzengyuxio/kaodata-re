#!/usr/bin/env python3
import zlib
import click
from PIL import Image
from PIL import ImageFile
import os
import os.path
import math
import io
from utils import grouper
from g1t import *
from sango import *
from nobu import *
from koei_stats import koei_person
from koei_games import *
from liberty import liberty
from celt import celt
from genpei import genpei
from kaodata_export import export
from biography import biography
from wiki_stats import stats_export
from persons_export import persons_export
from events_export import events_export
from ordo_export import ordo_export
from places_export import places_export, places_label
from items_export import items_export
from scenarios_export import scenarios_export
from genpei_extras import genpei_extras
from kouryuuki_extras import kouryuuki_extras
from koukai_extras import koukai_extras
from koukai2_extras import koukai2_extras
from koukaigd_extras import koukaigd_extras
from koukai3_extras import koukai3_extras
from nobu4_extras import nobu4_extras
from nobu5_extras import nobu5_extras
from nobu6_extras import nobu6_extras
from nobu12_extras import nobu12_extras
from san4_extras import san4_extras
from san5_extras import san5_extras
from san12_extras import san12_extras
from san13_extras import san13_extras
from san14_extras import san14_extras
from koukai4_extras import koukai4_extras
from taikoh5_extras import taikoh5_extras
from nobu7_extras import nobu7_extras
from nobu8_extras import nobu8_extras
from nobu9_extras import nobu9_extras
from nobu10_extras import nobu10_extras
from nobu11_extras import nobu11_extras
from nobu13_extras import nobu13_extras
from nobu14_extras import nobu14_extras
from nobu15_extras import nobu15_extras
from nobu16_extras import nobu16_extras
from santsukuru_extras import santsukuru_extras
from san7_extras import san7_extras
from san8_extras import san8_extras
from san9_extras import san9_extras
from san10_extras import san10_extras
from san11_extras import san11_extras
from genghis_extras import genghis_extras
from genchou_extras import genchou_extras
from genghis4_extras import genghis4_extras
from sanr_extras import sanr_extras
from suikoden2_extras import suikoden2_extras
from tk3_extras import tk3_extras
from eiketsu_script import eiketsu_scenario
from koumei_script import scenario as koumei_scenario
from eiketsu5_script import scenario as eiketsu5_scenario
from san1 import san1
from san2 import san2
from san3 import san3


@click.group()
def dekoei():
    """dekoei command"""
    pass


@click.group()
def san10():
    """三國志X

    \b
    File List:
        Grp\GpkFace1.s10
        Grp\GpkFace2.s10
        Grp\GpkFaceL.s10
        Grp\GpkFaceS.s10
        Grp\GpkFaceT.s10
        Grp\GrpFaceL.s10 832
        Grp\GrpFaceS.s10 1451, 分左右面向
        Grp\GrpFaceT.s10 832
        P_Face.s9
    """
    pass


@click.group()
def san11():
    """三國志11

    \b
    File List:
        San11Face00.fce

    Example:

        dekoei.py san11 face -f San11Face00.fce --prefix "SAN11_WIN_F"
    """
    pass


@click.group()
def san12():
    """三國志12

    \b
    File List:
        <placeholder>

    Example:

        dekoei.py san12 face -f KAO/SAN12_KAO_W_L.S12  --index KAO/SAN12_KAODATA.S12 --tag SAN12LARGE --prefix "SAN12_WIN_FL"
        dekoei.py san12 face -f KAO/SAN12_ADD00_KAO_W_L.S12  --index KAO/SAN12_ADD00.dat --tag SAN12LARGE --prefix "SAN12_WIN_FL"
        dekoei.py san12 face -f KAO/SAN12_ADD20_KAO_W_L.S12  --index KAO/SAN12_ADD20.dat --tag SAN12LARGE --prefix "SAN12_WIN_FL"
        dekoei.py san12 face -f KAO/SAN12_ADD21_KAO_W_L.S12  --index KAO/SAN12_ADD21.dat --tag SAN12LARGE --prefix "SAN12_WIN_FL"
        dekoei.py san12 face -f KAO/SAN12_SP0_KAO_W_L.S12  --index KAO/SAN12_SP0.dat --tag SAN12LARGE --prefix "SAN12_WIN_FL"

        dekoei.py san12 face -f KAO/SAN12_KAO_F_M.S12  --index KAO/SAN12_KAODATA.S12 --tag SAN12SMALL --prefix "SAN12_WIN_FM"
        dekoei.py san12 face -f KAO/SAN12_ADD00_KAO_F_M.S12  --index KAO/SAN12_ADD00.dat --tag SAN12SMALLA00 --prefix "SAN12_WIN_FM"
        dekoei.py san12 face -f KAO/SAN12_ADD20_KAO_F_M.S12  --index KAO/SAN12_ADD20.dat --tag SAN12SMALLA20 --prefix "SAN12_WIN_FM"
        dekoei.py san12 face -f KAO/SAN12_ADD21_KAO_F_M.S12  --index KAO/SAN12_ADD21.dat --tag SAN12SMALLA21 --prefix "SAN12_WIN_FM"
        dekoei.py san12 face -f KAO/SAN12_SP0_KAO_F_M.S12  --index KAO/SAN12_SP0.dat --tag SAN12SMALLSP --prefix "SAN12_WIN_FM"
    """
    pass


@click.group()
def san13():
    """三國志13

    \b
    File List:
        <placeholder>

    Example:
    """
    pass


@click.group()
def san14():
    """三國志14

    \b
    File List:
        <placeholder>

    Example:
    """
    pass


def get_codes(data):
    codes = []
    stream = bitarray.bitarray()
    stream.frombytes(data)
    c1, c2 = 0, 0
    cursor = 0
    pos_end = len(data)*8
    l = 0
    while True:
        bit = stream[cursor]
        cursor += 1
        c1 = (c1 << 1) | bit
        l += 1
        if not bit:
            for i in range(l):
                c2 = (c2 << 1) | stream[cursor]
                cursor += 1
            codes.append(c1+c2)
            c1, c2 = 0, 0
            l = 0
        if cursor >= pos_end:
            break
    return codes


def ls11_decode_data(data, dictionary, orig_size):
    original_bytes = bytearray(orig_size)
    pos = 0

    codes = get_codes(data)
    # print('[{}] {}'.format(i, codes))
    # print('{:03d}: [{}]: ({}, {}, {}) ({}, {})'.format(i, pos, *encode_infos[i], len(data), size_of_codes(codes)))
    offset = 0
    count_in_block = 0
    for code in codes:
        # if pos >= original_size:
        #     break
        if count_in_block >= orig_size:
            continue
        if offset > 0:
            length = 3 + code
            for _ in range(length):
                original_bytes[pos] = original_bytes[pos-offset]
                pos += 1
                count_in_block += 1
                if count_in_block >= orig_size:
                    break
            offset = 0
        elif code < 256:
            original_bytes[pos] = dictionary[code]
            pos += 1
            count_in_block += 1
        else:
            offset = code - 256
    return bytes(original_bytes)


def load_palette_data(data: bytes, reverse: bool):
    color_bytes = [data[i:i+4] for i in range(0, 1024, 4)]
    if reverse:
        return [tuple(x[2::-1]+x[3:]) for x in color_bytes]  # [b, g, r, a] -> [r, g, b, a]
    return [tuple(x) for x in color_bytes]


def san10_load_face(filename, count):
    face_images = []
    with open(filename, 'rb') as f:
        f.seek(12)
        group_count = int.from_bytes(f.read(2), 'little')
        print(group_count)
        f.read(6)
        dictionary = f.read(256)
        group_infos = []
        for _ in range(group_count):
            face_w = int.from_bytes(f.read(4), 'little')  # (S) 40000000; (T) 20000000
            face_h = int.from_bytes(f.read(4), 'little')  # (S) 50000000; (T) 28000000
            orig_size = int.from_bytes(f.read(4), 'little')  # 00090000
            pack_size = int.from_bytes(f.read(4), 'little')  # 00090000
            start_pos = int.from_bytes(f.read(4), 'little')  #
            f.read(4)  # 01030000 (?)
            group_infos.append((face_w, face_h, orig_size, pack_size, start_pos))

        count = min(group_count, count)
        for i in range(count):
            face_w, face_h, orig_size, pack_size, start_pos = group_infos[i]
            data_size = face_w * face_h
            f.seek(start_pos)
            pack_data = f.read(pack_size)
            face_data, palette_data = bytes(), bytes()
            if pack_size != orig_size:
                pack_data = ls11_decode_data(pack_data, dictionary, orig_size)
                print('[{}] RLE Decode: ({}, {}, {})'.format(i, orig_size, pack_size, len(pack_data)))
            face_data = pack_data[:data_size]
            palette_data = pack_data[data_size:]
            palette = load_palette_data(palette_data, True)
            image = Image.new('RGB', (face_w, face_h), color=(55, 55, 55))
            for px_idx in range(data_size):
                x, y = px_idx % face_w, px_idx // face_w
                color_index = face_data[px_idx]
                image.putpixel((x, y), palette[color_index])
            face_images.append(image)
    return face_images


def san11_load_face(data, face_w, face_h, bpp):
    image = Image.new('RGB', (face_w, face_h), color=(55, 55, 55))
    data_size = face_w * face_h
    if bpp == 8:
        face_data = data[:data_size]
        palette_data = data[data_size:]
        palette = load_palette_data(palette_data, False)
        for px_idx in range(data_size):
            x, y = px_idx % face_w, px_idx // face_w
            color_index = face_data[px_idx]
            image.putpixel((x, y), palette[color_index])
        return image
    if bpp == 24:
        for px_idx in range(data_size):
            x, y = px_idx % face_w, px_idx // face_w
            color = [data[px_idx*3+i] for i in range(3)]
            color.reverse()
            image.putpixel((x, y), tuple(color))
        return image
    else:  # bpp == 32
        for px_idx in range(data_size):
            x, y = px_idx % face_w, px_idx // face_w
            color = [data[px_idx*4+i] for i in range(4)]
            color = color[2::-1] + color[3:]
            image.putpixel((x, y), tuple(color))
        return image


def save_faces(face_images, face_w, face_h, prefix, out_dir, crop_size=None):
    is_save_index = False if face_w > 128 else True
    count = len(face_images)
    if type(face_images) == list:
        face_images = dict(zip(range(1, count+1), face_images))

    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    # save single
    print('saving single files, count={}'.format(count))
    for idx, img in face_images.items():
        out_filename = '{}/{}{:04d}.png'.format(out_dir, prefix, idx + 1)
        if crop_size is not None:
            img = img.crop(crop_size)
        img.save(out_filename)
        print("... save {}".format(out_filename))

    # save index
    if is_save_index:
        print('saving index file')
        img_w = face_w * 16
        img_h = face_h * math.ceil(count / 16)
        index_image = Image.new('RGB', (img_w, img_h), color=(55, 55, 55))
        out_filename = '{}/{}00-INDEX.png'.format(out_dir, prefix)
        for idx, img in enumerate(face_images.values()):
            pos_x = (idx % 16) * face_w
            pos_y = (idx // 16) * face_h
            if crop_size is not None:
                index_image.paste(img.crop(crop_size), (pos_x, pos_y))
            else:
                index_image.paste(img, (pos_x, pos_y))
        index_image.save(out_filename)


def san12_decode_group(f, start_pos: int, data_size: int, crop_w, crop_h, face_w, face_h, indexes=None):
    print(start_pos, data_size)
    f.seek(start_pos)
    group_header = f.read(4)  # "LINK"
    group_count = int.from_bytes(f.read(4), 'little')
    group_u1 = f.read(8)  # (face:2000) 20000000 d0070000, (item:179) 20000000 b3000000
    group_u2 = f.read(16)  # A03E0000 00000000 00000000 00000000
    block_infos = []
    for _ in range(group_count):
        block_start_pos = int.from_bytes(f.read(4), 'little')
        block_data_size = int.from_bytes(f.read(4), 'little')
        block_infos.append((block_start_pos, block_data_size))
    face_images = {}
    crop_size = crop_w * crop_h * 4
    for idx, block_info in enumerate(block_infos):
        block_start_pos, block_data_size = block_info
        f.seek(start_pos + block_start_pos)
        header = f.read(8)  # header, "GT1G0500" or "G1TG0050"
        endian = 'little' if header == b"GT1G0500" else 'big'
        block_size = int.from_bytes(f.read(4), endian)  # data size
        if block_size < 32 * 32:
            print('... [{}] skipped, no data'.format(idx))
            continue
        print('... [{}][{}] read, block_start_pos: {}, block_size: {}'.format(
            idx, header, block_start_pos, block_size))
        f.read(32)  # unknown
        px_data = f.read(crop_size)
        image = san11_load_face(px_data, crop_w, crop_h, 32)
        if indexes is None:
            face_images[idx] = image
        else:
            face_images[indexes[idx]] = image
    return face_images


def decode_raw(data, alpha=True, crop=None, out_dir='.', prefix='TEST_F'):
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)
        os.makedirs(out_dir + '/gt1g')
        os.makedirs(out_dir + '/dds')
        os.makedirs(out_dir + '/alpha')
        os.makedirs(out_dir + '/rgb')

    f = io.BytesIO(data)
    cnt = int.from_bytes(f.read(4), 'little')
    block_infos = []
    for _ in range(cnt):
        start_pos = int.from_bytes(f.read(4), 'little')
        data_size = int.from_bytes(f.read(4), 'little')
        block_infos.append((start_pos, data_size))
    # cnt = 1  # breaker
    for i in range(cnt):
        start_pos, data_size = block_infos[i]
        f.seek(start_pos)
        block_data = f.read(data_size)
        # print(block_data[:3])
        print('[*-zp:{:04d}]          start_pos:{}, data_size:{}'.format(i, start_pos, data_size))
        # if i < 200:  # breaker
        #     continue
        if block_data[:3] == b'zp1':  # zp1
            # print('decode zp1')
            decode_zp1(block_data, alpha, crop, i, out_dir, prefix)
        else:
            print('unknown how to decode')

# all_block_size = []


def decode_zp1(data, alpha=True, crop_size=None, idx=0, out_dir='.', prefix='TEST_F', output_all=False):
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)
        os.makedirs(out_dir + '/gt1g')
        os.makedirs(out_dir + '/dds')
        os.makedirs(out_dir + '/alpha')
        os.makedirs(out_dir + '/rgb')
    f = io.BytesIO(data)
    f.read(4)  # header 'zp1 '
    sz = int.from_bytes(f.read(4), 'little')
    f.read(4)  # unknown
    cnt = int.from_bytes(f.read(4), 'little')
    block_sizes = []
    for _ in range(cnt):
        block_sizes.append(int.from_bytes(f.read(4), 'little'))
    # all_block_size.extend(block_sizes)
    # sorted(all_block_size)
    # print('[*-zp:{:04d}]          min,max:({}, {})'.format(idx, all_block_size[0], all_block_size[-1]))
    gt1g_file = bytearray()
    f.seek(2048)
    print('[*-zp:{:04d}]          count:{}'.format(idx, cnt))
    for i in range(cnt):
        bsz_intable = block_sizes[i]
        start_pos = f.tell()
        raw_size = f.read(4)
        bsz_inblock = int.from_bytes(raw_size, 'little')
        read_size = math.ceil(bsz_intable/128) * 128 - 4
        zipped = f.read(read_size)
        if abs(bsz_inblock - bsz_intable) > 8:
            gt1g_file.extend(raw_size)
            gt1g_file.extend(zipped)
            print('          [-zlib:{:02d}] start_pos:{}, read_size:{}, RAWDATA: {}'.format(i,
                  start_pos, read_size, bsz_intable))
        else:
            new_file = zlib.decompress(zipped)
            print('          [-zlib:{:02d}] start_pos:{}, read_size:{}, new_file size: {} ({})'.format(i,
                  start_pos, read_size, len(new_file), hex(len(new_file))))
            gt1g_file.extend(new_file)

        # ## to images
        # images = decode_gt1g(new_file)
        # if images is None:
        #     continue
        # elif len(images) == 1:
        #     out_filename = '{}/{}{:04d}.png'.format(out_dir, prefix, idx)
        #     img = images[0].crop(crop_size) if alpha else images[0].crop(crop_size).convert('RGB')
        #     img.save(out_filename)
        # else:
        #     for frame_idx, img in enumerate(images):
        #         out_filename = '{}/{}{:04d}_{:02d}.png'.format(out_dir, prefix, idx, frame_idx)
        #         aimg = img.crop(crop_size) if alpha else img.crop(crop_size).convert('RGB')
        #         aimg.save(out_filename)
        # ## to decompressed files
        # out_filename = '{}/TEST{}-{:04d}.dat'.format(out_dir, idx, i)
        # with open(out_filename, 'xb') as fout:
        #     fout.write(new_file)
    # TODOS
    # - save gt1g file for check
    # - save DDS files for check
    gt1g_out_filename = '{}/gt1g/{}{:04d}.gt1g'.format(out_dir, prefix, idx)
    with open(gt1g_out_filename, 'xb') as fout:
        fout.write(gt1g_file)
    images = decode_gt1g(gt1g_file)
    if images is None:
        print('decode gt1g error')
        return
    elif len(images) == 1:
        aimg = Image.open(images[0])
        out_filename_alpha = '{}/alpha/{}{:04d}.png'.format(out_dir, prefix, idx)
        out_filename_rgb = '{}/rgb/{}{:04d}.png'.format(out_dir, prefix, idx)
        aimg = aimg.crop(crop_size)
        aimg.save(out_filename_alpha)
        aimg = aimg.convert('RGB')
        aimg.save(out_filename_rgb)
    else:
        for frame_idx, img in enumerate(images):
            # images.append(Image.open(fout))
            out_filename = '{}/dds/{}{:04d}_{:02d}.dds'.format(out_dir, prefix, idx, frame_idx)
            # print('frame_idx:{}, size:{}'.format(frame_idx, img.size))
            with open(out_filename, 'wb') as f:
                img.seek(0)
                f.write(img.read())
                img.seek(0)
                # img.save(out_filename)
            if frame_idx == 2 or output_all:
                out_filename_alpha = '{}/alpha/{}{:04d}.png'.format(out_dir, prefix, idx)
                out_filename_rgb = '{}/rgb/{}{:04d}.png'.format(out_dir, prefix, idx)
                if output_all:
                    out_filename_alpha = '{}/alpha/{}{:04d}_{}.png'.format(out_dir, prefix, idx, frame_idx)
                    out_filename_rgb = '{}/rgb/{}{:04d}_{}.png'.format(out_dir, prefix, idx, frame_idx)
                aimg = Image.open(img)
                aimg = aimg.crop(crop_size)
                aimg.save(out_filename_alpha)
                aimg = aimg.convert('RGB')
                aimg.save(out_filename_rgb)


def decode_gt1g(data, idx=0):
    """
    return dds image
    """
    f = io.BytesIO(data)
    g1t_size = len(data)

    # g1t_header (28 or 32 bytes)
    header = f.read(4)  # header, "GT1G"
    endian = 'little' if header == b"GT1G" else 'big'
    version = f.read(4)  # version, "0600"
    total_size = int.from_bytes(f.read(4), endian)  # data size
    if total_size < 32 * 32:
        print('... [{}] skipped, no data'.format(idx))
        return
    header_size = int.from_bytes(f.read(4), endian)  # header size
    nb_textures = int.from_bytes(f.read(4), endian)
    platform = int.from_bytes(f.read(4), endian)  # platform
    extra_size = int.from_bytes(f.read(4), endian)
    print('... [{}][{}] read, block_size: {}, {}, {}, {}, {}'.format(
        idx, header, total_size, header_size, nb_textures, platform, extra_size))

    # offset table (4 * nb_textures)
    f.seek(header_size)
    offset_tables = []
    for i in range(nb_textures):
        offset_tables.append(int.from_bytes(f.read(4), 'little'))
    # print('offset_table', offset_tables)

    print('TYPE OFFSET     SIZE       NAME           DIMENSIONS MIPMAPS PROPS')
    images = []
    for i in range(nb_textures):
        f.seek(header_size+offset_tables[i])
        mm = int.from_bytes(f.read(1), 'little')  # z_mipmaps, mipmaps
        tex_mipmaps = (mm >> 4) & 0x0F
        tex_z_mipmaps = mm & 0x0F
        tex_type = f.read(1)  # DDS_FORMAT_DXT5 0x08
        texture_format = DDS_FORMAT.DXT5
        if tex_type == b'\x06':
            texture_format = DDS_FORMAT.DXT1
        dx_dy = int.from_bytes(f.read(1), 'little')
        tex_dy = (dx_dy >> 4) & 0x0F
        tex_dx = dx_dy & 0x0F
        flags = f.read(5)
        data_size = int.from_bytes(f.read(4), 'little')  # should only 0 or 0x0c or 0x10 or 0x14, extra flag size
        if data_size >= 0x0c:
            flag_depth = f.read(4)
            flag1 = f.read(4)  # number of frames
        texture_size = 0
        if i + 1 == nb_textures:  # last one
            texture_size = g1t_size - header_size
            texture_size -= data_size
            texture_size -= len(offset_tables) * 4
        else:
            texture_size = offset_tables[i+1] - offset_tables[i]
        dims = '{}x{}'.format(1 << tex_dx, 1 << tex_dy)
        texture_size -= 8  # sizeof g1t_tex_header
        print('{} {} {} {} {}'.format(texture_format,
                                      header_size+extra_size+offset_tables[i],
                                      texture_size,
                                      dims,
                                      tex_mipmaps
                                      ))
        # TYPE OFFSET     SIZE       NAME                   DIMENSIONS MIPMAPS PROPS
        # 0x08 0x00000024 0x00004000 test_new_file0\000.dds 128x128    1       -
        # expected SIZE: 16384, actual 16384 g1t_size: 16440, header_size: 32
        print()
        print('format:{}(tex_type: {}), dx:{}, dy:{}, mipmap:{}, flags:{}'.format(
            texture_format, tex_type, tex_dx, tex_dy, tex_mipmaps, flags))
        dds_header = write_dds_header(texture_format, 1 << tex_dx, 1 << tex_dy, tex_mipmaps, flags)
        fout = io.BytesIO(b'')
        fout.write(dds_header)
        # with open('dds_header.dat','wb') as ffout:
        #     fout.seek(0)
        #     ffout.write(fout.read())

        # data
        dds_data_start_pos = header_size + offset_tables[i] + 20
        dds_data_size = 0
        if i != nb_textures - 1:  # not last one
            dds_data_size = offset_tables[i+1] - offset_tables[i]
        else:
            dds_data_size = g1t_size - offset_tables[i]
        dds_data_size -= 20
        f.seek(dds_data_start_pos)
        fout.write(f.read(texture_size))

        images.append(fout)
        # images.append(Image.open(fout))
    return images


@click.command(help="顏CG解析")
@click.option('-f', '--face', 'face_file', help="頭像檔案", required=True)
@click.option('-t', '--tag', 'tag', default='SAN10', help='')
@click.option('--count', 'count', default=9999, help='')
@click.option('--prefix', 'prefix', help='')
@click.option('--image-size',
              type=click.Choice(['L', 'S', 'T'], case_sensitive=False),
              help='頭像尺寸 L 240x240,\n S:  64x 80,\n T: 32x40')
def san10_face(face_file, tag, image_size, prefix, count):
    """三國志 X 頭像解析"""
    image_size_spec = {"L": (240, 240), "S": (64, 80), "T": (32, 40)}
    face_w, face_h = image_size_spec[image_size]
    face_images = san10_load_face(face_file, count)
    save_faces(face_images, face_w, face_h, prefix, tag)


@click.command(help="顏CG解析")
@click.option('-f', '--face', 'face_file', help="頭像檔案", required=True)
@click.option('-t', '--tag', 'tag', default='SAN11', help='')
@click.option('--count', 'count', default=9999, help='')
@click.option('--prefix', 'prefix', help='')
def san11_face(face_file, tag, prefix, count):
    """三國志 X 頭像解析"""
    if not os.path.exists(tag):
        os.makedirs(tag)
        os.makedirs(tag+"/LARGE")
        os.makedirs(tag+"/SMALL1")
        os.makedirs(tag+"/SMALL2")

    with open(face_file, 'rb') as f:
        header = f.read(12)
        count1 = int.from_bytes(f.read(4), 'little')
        count2 = int.from_bytes(f.read(4), 'little')
        # print(count1, count2)
        f.read(count1 * 4)  # unknown
        block_infos = []
        for _ in range(count2):
            start_pos = int.from_bytes(f.read(4), 'little')
            data_size = int.from_bytes(f.read(4), 'little')
            block_infos.append((start_pos, data_size))
        small_images = []
        other_images = []
        large_count, small_count, other_count = 0, 0, 0
        counting = 0
        for idx, block_info in enumerate(block_infos):
            if counting >= count:
                break
            start_pos, data_size = block_info
            if data_size == 0:
                continue
            f.seek(start_pos)
            # pic_entry header, 24 bytes
            pe_sig = f.read(8)  # WFTX0010
            pe_size = int.from_bytes(f.read(4), 'little')
            pe_unknown1 = f.read(4)  # 0x01000000 (LARGE, SMALL all 1)
            face_w = int.from_bytes(f.read(2), 'little')
            face_h = int.from_bytes(f.read(2), 'little')
            bpp = int.from_bytes(f.read(1), 'little')  # 0x18 or 0x08
            pe_unknown2 = f.read(3)  # 0x000000 or 0x010000 (LARGE all 0, SMALL 大多 0, 8BPP or 有色盤者 1)
            pe_data = f.read(pe_size-24)

            # extract face image
            image = san11_load_face(pe_data, face_w, face_h, bpp)
            out_filename = ""
            if face_w == 240 and face_h == 240:
                large_count += 1
                out_filename = '{}/LARGE/{}L{:04d}.png'.format(tag, prefix, idx + 1)
            elif face_w == 64 and face_h == 80:
                small_count += 1
                small_images.append(image)
                out_filename = '{}/SMALL1/{}S{:04d}.png'.format(tag, prefix, idx + 1)
                if small_count % 2 == 0:
                    out_filename = '{}/SMALL2/{}S{:04d}.png'.format(tag, prefix, idx + 1)
            else:
                other_count += 1
                # other_images.append(image)
                # if pe_unknown2 != b'\x00\x00\x00':
                #     print('[{:04d}] {:>10s} {}, {}'.format(idx, hex(start_pos), data_size, pe_unknown2))
            # save single
            if out_filename != "":
                image.save(out_filename)
                print("... save {}".format(out_filename))
                counting += 1
        # save index
        print('saving index file')
        small_face_w = 64
        small_face_h = 80
        img_w = small_face_w * 16
        img_h = small_face_h * math.ceil(small_count / 2 / 16)
        index_image1 = Image.new('RGB', (img_w, img_h), color=(55, 55, 55))
        index_image2 = Image.new('RGB', (img_w, img_h), color=(55, 55, 55))
        out_filename1 = '{}/{}S00-INDEX1.png'.format(tag, prefix)
        out_filename2 = '{}/{}S00-INDEX2.png'.format(tag, prefix)
        for idx, img_pair in enumerate(grouper(small_images, 2, incomplete='ignore')):
            pos_x = (idx % 16) * small_face_w
            pos_y = (idx // 16) * small_face_h
            index_image1.paste(img_pair[0], (pos_x, pos_y))
            index_image2.paste(img_pair[1], (pos_x, pos_y))
        index_image1.save(out_filename1)
        index_image2.save(out_filename2)

        # final print
        print('LARGE:{}, SMALL:{}, OTHER:{}'.format(large_count, small_count, other_count))
        print('total counting: {}'.format(counting))


@click.command(help="顏CG解析")
@click.option('-f', '--face', 'face_file', help="頭像檔案", required=True)
@click.option('--index', 'index_file', help="索引檔案")
@click.option('-t', '--tag', 'tag', default='SAN12', help='')
@click.option('--count', 'count', default=9999, help='')
@click.option('--prefix', 'prefix', help='')
def san12_face(face_file, index_file, tag, prefix, count):
    if index_file is not None:
        face_w, face_h, canvas_w, canvas_h = 32, 32, 32, 32
        if "F_M" in face_file:
            face_w, face_h, canvas_w, canvas_h = 48, 60, 64, 64
        elif "W_S" in face_file:
            face_w, face_h, canvas_w, canvas_h = 90, 128, 128, 128
        elif "W_L" in face_file:
            face_w, face_h, canvas_w, canvas_h = 360, 512, 512, 512
        indexes = []
        with open(index_file, 'rb') as f:
            header = f.read(3)
            print('header: {}'.format(header))
            if header == b"S12":
                print("This is a S12 index file.")
                indexes = None
            else:
                f.seek(0)
                idx_count = int.from_bytes(f.read(4), 'little')
                while True:
                    raw = f.read(4)
                    if raw == b'':
                        break
                    indexes.append(int.from_bytes(raw, 'little'))
        with open(face_file, 'rb') as f:
            start_pos, data_size = 0, -1
            face_images = san12_decode_group(f, start_pos, data_size, canvas_w, canvas_h, face_w, face_h, indexes)
            save_faces(face_images, face_w, face_h, prefix, tag, crop_size=(0, 0, face_w, face_h))
        return
    with open(face_file, 'rb') as f:
        header = f.read(4)
        count = int.from_bytes(f.read(4), 'little')
        u = f.read(8)  # 01000000 00000000, unknown
        print(' '.join(['%02x' % b for b in u]))
        group_infos = []
        for _ in range(count):
            start_pos = int.from_bytes(f.read(4), 'little')
            data_size = int.from_bytes(f.read(4), 'little')
            group_infos.append((start_pos, data_size))
        for idx, group_info in enumerate(group_infos):
            start_pos, datasize = group_info
            f.seek(start_pos)
            group_header = f.read(4)
            group_count = int.from_bytes(f.read(4), 'little')
            group_u = f.read(8)  # (face:2000) 20000000 d0070000, (item:179) 20000000 b3000000
            group_u2 = f.read(16)  # A03E0000 00000000 00000000 00000000
            print('[{}{}] {:5d}: {}'.format(group_header, idx, group_count, ' '.join(['%02x' % b for b in group_u])))
            # groups
            # [0] FACE 64x64x32bpp, 2000 (48x60)
            # [1] FACE 32x32x32bpp, 2000
            # [2] BUST 512x512x32bpp, 2000 (360x512)
            # [3] BUST 128x128x32bpp, 2000 (90x128)
            # [4] ITEM, 179
            # [5] 'LZP2' --17bytes-> 'LINK'
        # start_pos, data_size = group_infos[0]
        # face_images = san12_decode_group(f, start_pos, data_size, 64, 64, 48, 60)
        # save_faces(face_images, 48, 60, prefix, tag, crop_size=(0, 0, 48, 60))
        start_pos, data_size = group_infos[2]
        face_images = san12_decode_group(f, start_pos, data_size, 512, 512, 360, 512)
        save_faces(face_images, 360, 512, prefix, tag, crop_size=(0, 0, 360, 512))


@click.command(help="顏CG解析")
@click.option('-d', '--data', 'data_file', help="資料檔案", required=True)
@click.option('-t', '--tag', 'tag', default='SAN13', help='')
@click.option('--count', 'count', default=9999, help='')
@click.option('--prefix', 'prefix', help='')
def san13_face(data_file, tag, prefix, count):
    data0 = data_file
    data1 = data_file.replace('0', '1')
    # print(data0, ':', data1)
    data_groups = []
    with open(data0, 'rb') as f:
        idx = 0
        while dd1 := f.read(8):
            start_pos = int.from_bytes(dd1, 'little')
            u1 = int.from_bytes(f.read(8), 'little')  # unzip size?
            size = int.from_bytes(f.read(8), 'little')
            u3 = int.from_bytes(f.read(8), 'little')  # zip or not
            # print('[{}] {}, {}'.format(idx, start_pos, size))
            data_groups.append((start_pos, u1, size, u3))
            idx += 1
    # [XSMALL]
    # group_idx = 20
    # crops = (0, 0, 72, 72)
    # alpha = False
    # [LARGE]
    # group_idx = 8
    # crops = (0, 0, 633, 900)
    # alpha = True
    # [XLARGE]
    # group_idx = 13
    # crops = None
    # alpha = True
    # [SMALL]
    group_idx = 22
    crops = None
    alpha = True
    ImageFile.LOAD_TRUNCATED_IMAGES = True

    start_pos, _, size, _ = data_groups[group_idx]
    img_infos = []
    with open(data1, 'rb') as f:
        f.seek(start_pos)
        data = f.read(size)
        print('[*]          start_pos:{}, read_size:{}'.format(start_pos, size))
        # decode_raw(data, alpha, crops,  out_dir=tag, prefix=prefix)
        decode_zp1(data, alpha, crops, 0, out_dir=tag, prefix=prefix, output_all=True)
        # img_count = int.from_bytes(f.read(4), 'little')
        # print(start_pos, img_count)
        # for idx in range(img_count):
        #     img_sp = int.from_bytes(f.read(4), 'little')
        #     img_sz = int.from_bytes(f.read(4), 'little')
        #     img_infos.append((img_sp, img_sz))
        #     print(idx, img_sp, img_sz, start_pos+img_sp)


@click.command(help="人物能力（CSV）")
@click.option("--game-dir", "game_dir", required=True, help="Steam 版安裝目錄（San10WPK.exe、Scenario/）")
@click.option("-s", "--scenario", help="只列這個劇本檔（如 Sce000.s10）")
def san10_person(game_dir, scenario):
    """
    dekoei.py san10 person --game-dir ../games/steam/628060 -s Sce000.s10
    """
    print(",".join(["劇本", "編號", "姓名"] + SAN10_STATS))
    for name in sorted(os.listdir(os.path.join(game_dir, "Scenario"))):
        if name.endswith(".s10") and scenario in (None, name):
            for row in load_san10_stats(os.path.join(game_dir, "San10WPK.exe"), os.path.join(game_dir, "Scenario", name)):
                print(",".join(map(str, (name, *row))))


@click.command(help="人物能力（CSV）")
@click.option("-f", "--file", "file", required=True, help="劇本檔（media/scenario/Scen000.s11；14 個劇本的能力相同）")
def san11_person(file):
    """
    dekoei.py san11 person -f ../games/san11pk-win/Scen000.s11
    """
    print(",".join(["編號", "姓名"] + SAN11_STATS))
    for row in load_san11_stats(file):
        print(",".join(map(str, row)))


@click.command(help="人物能力（CSV）")
@click.option("-f", "--file", "file", required=True, help="劇本檔（PK/Scenario/Scenario0.dat；PK 各劇本的能力相同）")
def san12_person(file):
    """
    dekoei.py san12 person -f ../games/steam/628080/PK/Scenario/Scenario0.dat
    """
    print(",".join(["編號", "姓名"] + SAN12_STATS))
    for row in load_san12_stats(file):
        print(",".join(map(str, row)))


@click.command(help="人物能力（CSV）")
@click.option("--game-dir", "game_dir", required=True, help="DATA0.S13、DATA1.S13 與 pk/ 所在目錄")
def san13_person(game_dir):
    """
    dekoei.py san13 person --game-dir ../games/san13pk-win
    """
    print(",".join(["編號", "姓名"] + SAN13_STATS))
    for row in load_san13_stats(game_dir):
        print(",".join(map(str, row)))


@click.command(help="人物能力（CSV）")
@click.option("-f", "--file", "file", required=True, help="劇本檔（如 0010_JP/scedaex01.s14）")
@click.option("--lang", type=click.Choice(["JP", "TC"]), default="JP")
@click.option("--base", is_flag=True, help="本體劇本（scedaNN.s14），不是 PK 的 scedaexNN.s14")
def san14_person(file, lang, base):
    """
    dekoei.py san14 person -f ../games/san14pk-win/0010_JP/scedaex01.s14
    """
    print(",".join(["編號", "姓名"] + SAN14_STATS))
    for row in load_san14_stats(file, lang, not base):
        print(",".join(map(str, row)))


san10.add_command(san10_face, "face")
san10.add_command(san10_person, "person")
san11.add_command(san11_face, "face")
san11.add_command(san11_person, "person")
san12.add_command(san12_face, "face")
san12.add_command(san12_person, "person")
san13.add_command(san13_face, "face")
san13.add_command(san13_person, "person")
san14.add_command(san14_person, "person")
dekoei.add_command(san1)
dekoei.add_command(san2)
dekoei.add_command(san3)
dekoei.add_command(san4)
dekoei.add_command(san5)
dekoei.add_command(san6)
dekoei.add_command(san7)
dekoei.add_command(san8)
dekoei.add_command(san9)
dekoei.add_command(san10)
dekoei.add_command(san11)
dekoei.add_command(san12)
dekoei.add_command(san13)
dekoei.add_command(san14)

dekoei.add_command(nobu3)
dekoei.add_command(nobu4)
dekoei.add_command(nobu_person, "nobu-person")
dekoei.add_command(koei_person, "koei-person")

dekoei.add_command(eiketsu)
dekoei.add_command(koumei)  # 孔明傳
dekoei.add_command(eiketsu5)  # 曹操傳
dekoei.add_command(europe)
dekoei.add_command(ishin)  # 維新之嵐
dekoei.add_command(ishin2)  # 維新之嵐2
dekoei.add_command(kohryuki)
dekoei.add_command(koukai)
dekoei.add_command(koukai2)
dekoei.add_command(koukai3)
dekoei.add_command(lempe)
dekoei.add_command(royal)
dekoei.add_command(suikoden)
dekoei.add_command(taikoh)  # 太閤立志傳
dekoei.add_command(tk2)
dekoei.add_command(winning)
dekoei.add_command(genpei)  # 源平合戰
dekoei.add_command(liberty)  # 獨立戰爭
dekoei.add_command(celt)  # 魔眼邪神
dekoei.add_command(export)  # kaodata 統一格式
dekoei.add_command(biography)  # 武將列傳（koei-wiki）
dekoei.add_command(stats_export, "stats-export")  # 武將能力值（koei-wiki）
dekoei.add_command(places_export, "places-export")  # 地點與戰場圖（koei-wiki）
dekoei.add_command(items_export, "items-export")  # 寶物（koei-wiki）
dekoei.add_command(scenarios_export, "scenarios-export")  # 劇本一覽（koei-wiki）
dekoei.add_command(places_label, "places-label")  # 大地圖的地名標籤（koei-wiki）
dekoei.add_command(persons_export, "persons-export")  # 人物全部欄位（koei-wiki）
dekoei.add_command(events_export, "events-export")  # 遊戲內事件的圖（koei-wiki）
dekoei.add_command(ordo_export, "ordo-export")  # オルド（後宮）的圖（koei-wiki）
dekoei.add_command(san4_extras, "san4-extras")  # 三國志IV 事件、插圖、道具
dekoei.add_command(san5_extras, "san5-extras")  # 三國志V 事件、插圖、道具
dekoei.add_command(san14_extras, "san14-extras")  # 三國志14 事件、插圖、寶物
dekoei.add_command(san13_extras, "san13-extras")  # 三國志13 事件、插圖、寶物
dekoei.add_command(san12_extras, "san12-extras")  # 三國志12 事件、插圖、名品
dekoei.add_command(nobu4_extras, "nobu4-extras")  # 信長4 事件、插圖、茶器
dekoei.add_command(nobu6_extras, "nobu6-extras")  # 信長6 事件、插圖、家宝、官位
dekoei.add_command(nobu5_extras, "nobu5-extras")  # 信長5 事件、插圖、家宝
dekoei.add_command(nobu12_extras, "nobu12-extras")  # 信長12 事件、插圖、家宝
dekoei.add_command(koukai_extras, "koukai-extras")  # 大航海 港口、交易品、道具、地圖
dekoei.add_command(koukai2_extras, "koukai2-extras")  # 大航海2 港口、交易品、船、道具、發現物、世界地圖
dekoei.add_command(koukaigd_extras, "koukaigd-extras")  # 大航海外傳 港口、交易品、船、道具、發現物、世界地圖
dekoei.add_command(koukai3_extras, "koukai3-extras")  # 大航海3 港口、交易品、道具、船、發現物、世界地圖
dekoei.add_command(koukai4_extras, "koukai4-extras")  # 大航海4 圖、道具、船、交易品、港口、劇本台詞
dekoei.add_command(genpei_extras, "genpei-extras")  # 源平合戦 劇本表、戰略地圖、圖、訊息與字串
dekoei.add_command(kouryuuki_extras, "kouryuuki-extras")  # 項劉記 地點表、大地圖
dekoei.add_command(taikoh5_extras, "taikoh5-extras")  # 太閤5 事件、插圖、道具、交易品、札、地圖
dekoei.add_command(nobu7_extras, "nobu7-extras")  # 信長7 事件、插圖、家宝、家紋、訊息、大地圖
dekoei.add_command(nobu8_extras, "nobu8-extras")  # 信長8 事件、插圖、家宝、官位、年表、訊息、地圖
dekoei.add_command(nobu9_extras, "nobu9-extras")  # 信長9 事件、插圖、家宝、家紋、事件名、訊息
dekoei.add_command(nobu10_extras, "nobu10-extras")  # 信長10 事件、插圖、家宝、家紋、官位、訊息、大地圖
dekoei.add_command(nobu11_extras, "nobu11-extras")  # 信長11 事件、插圖、家宝、家紋、官位、役職、訊息
dekoei.add_command(nobu13_extras, "nobu13-extras")  # 信長13 事件、插圖、家宝
dekoei.add_command(nobu14_extras, "nobu14-extras")  # 信長14 頭像、事件、插圖、家宝
dekoei.add_command(nobu15_extras, "nobu15-extras")  # 信長15 事件、插圖、家宝
dekoei.add_command(nobu16_extras, "nobu16-extras")  # 信長16 事件、插圖、家宝、歷代頭像
dekoei.add_command(santsukuru_extras, "santsukuru-extras")  # 三国志ツクール 事件圖、戰利品、41 州地圖、訊息
dekoei.add_command(san7_extras, "san7-extras")  # 三國志VII 事件、插圖、寶物、兵裝、訊息、列傳
dekoei.add_command(san8_extras, "san8-extras")  # 三國志VIII 事件、插圖、寶物、列傳、訊息
dekoei.add_command(san9_extras, "san9-extras")  # 三國志IX 事件、插圖、寶物、兵法、訊息、列傳
dekoei.add_command(san10_extras, "san10-extras")  # 三國志X 事件、插圖、寶物、訊息
dekoei.add_command(san11_extras, "san11-extras")  # 三國志11 事件、插圖、寶物、規則表、訊息
dekoei.add_command(genghis_extras, "genghis-extras")  # ジンギスカン 國、相鄰、大地圖、人物、圖片
dekoei.add_command(genchou_extras, "genchou-extras")  # 元朝秘史 國、勢力、人物欄位、大地圖
dekoei.add_command(genghis4_extras, "genghis4-extras")  # 成吉思汗IV 劇本表、人物、列傳、地圖、寶物
dekoei.add_command(sanr_extras, "sanr-extras")  # 三國志風雲再起 頭像、地圖、戰場圖與其他圖
dekoei.add_command(suikoden2_extras, "suikoden2-extras")  # 水滸傳 天導108星 頭像、圖、sprite、地面貼圖、州地圖
dekoei.add_command(tk3_extras, "tk3-extras")  # 提督の決断III PK 插圖、事件圖、地圖、兵器表與資料卡
dekoei.add_command(eiketsu_scenario, "eiketsu-scenario")  # 英傑傳 劇本腳本：戰場、部署、事件
dekoei.add_command(koumei_scenario, "koumei-scenario")  # 孔明傳 劇本腳本：戰場、部署、事件
dekoei.add_command(eiketsu5_scenario, "eiketsu5-scenario")  # 曹操傳 劇本腳本：戰場、部署、事件、跳關

# The per-game face / person subcommands predate the export commands (export, persons-export, koei-person,
# nobu-person); kept working, but marked legacy in the help.
for _group in dekoei.commands.values():
    if isinstance(_group, click.Group):
        for _name in ("face", "person"):
            if _name in _group.commands:
                _cmd = _group.commands[_name]
                _cmd.short_help = f"[legacy] {_cmd.get_short_help_str()}"
                _cmd.help = f"[legacy] {_cmd.help or ''}"

if __name__ == '__main__':
    dekoei()
