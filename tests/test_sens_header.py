#!/usr/bin/env python3
"""
测试读取 SENS 文件头部信息
"""
import struct
import sys

def read_sens_header(sens_file):
    """读取并打印 SENS 文件头部信息"""
    with open(sens_file, 'rb') as f:
        # 读取前几个字节并打印
        print("=" * 60)
        print("SENS 文件头部解析")
        print("=" * 60)
        
        # Version (4 bytes)
        version_bytes = f.read(4)
        version = struct.unpack('I', version_bytes)[0]
        print(f"\n[偏移 0-3] Version: {version}")
        print(f"  原始字节: {version_bytes.hex()}")
        
        # String length (8 bytes)
        strlen_bytes = f.read(8)
        strlen = struct.unpack('Q', strlen_bytes)[0]
        print(f"\n[偏移 4-11] String length: {strlen}")
        print(f"  原始字节: {strlen_bytes.hex()}")
        
        # Scene name
        if strlen > 0 and strlen < 1000:  # 合理的字符串长度
            scene_name = f.read(strlen).decode('utf-8')
            print(f"\n[偏移 12-{12+strlen-1}] Scene name: {scene_name}")
        else:
            print(f"\n⚠️ 字符串长度异常: {strlen}")
            return
        
        # 记录当前位置
        current_pos = f.tell()
        print(f"\n当前文件位置: {current_pos}")
        
        # Depth width & height (4 bytes each)
        dw_bytes = f.read(4)
        dw = struct.unpack('I', dw_bytes)[0]
        print(f"\n[偏移 {current_pos}] Depth width: {dw}")
        print(f"  原始字节: {dw_bytes.hex()}")
        
        dh_bytes = f.read(4)
        dh = struct.unpack('I', dh_bytes)[0]
        print(f"\n[偏移 {current_pos+4}] Depth height: {dh}")
        print(f"  原始字节: {dh_bytes.hex()}")
        
        # Color width & height (4 bytes each)
        cw_bytes = f.read(4)
        cw = struct.unpack('I', cw_bytes)[0]
        print(f"\n[偏移 {current_pos+8}] Color width: {cw}")
        print(f"  原始字节: {cw_bytes.hex()}")
        
        ch_bytes = f.read(4)
        ch = struct.unpack('I', ch_bytes)[0]
        print(f"\n[偏移 {current_pos+12}] Color height: {ch}")
        print(f"  原始字节: {ch_bytes.hex()}")
        
        # Depth shift (4 bytes float)
        ds_bytes = f.read(4)
        ds = struct.unpack('f', ds_bytes)[0]
        print(f"\n[偏移 {current_pos+16}] Depth shift: {ds}")
        print(f"  原始字节: {ds_bytes.hex()}")
        
        # Number of frames (8 bytes)
        nf_bytes = f.read(8)
        nf = struct.unpack('Q', nf_bytes)[0]
        print(f"\n[偏移 {current_pos+20}] Number of frames: {nf}")
        print(f"  原始字节: {nf_bytes.hex()}")
        
        print("\n" + "=" * 60)
        print("摘要:")
        print("=" * 60)
        print(f"版本: {version}")
        print(f"场景名称: {scene_name if strlen < 1000 else 'ERROR'}")
        print(f"深度分辨率: {dw}x{dh}")
        print(f"颜色分辨率: {cw}x{ch}")
        print(f"深度缩放: {ds}")
        print(f"帧数: {nf}")
        
        # 检查合理性
        print("\n合理性检查:")
        if dw > 0 and dw < 10000 and dh > 0 and dh < 10000:
            print(f"✅ 深度分辨率合理")
        else:
            print(f"❌ 深度分辨率异常")
            
        if cw > 0 and cw < 10000 and ch > 0 and ch < 10000:
            print(f"✅ 颜色分辨率合理")
        else:
            print(f"❌ 颜色分辨率异常")
            
        if nf > 0 and nf < 100000:
            print(f"✅ 帧数合理")
        else:
            print(f"❌ 帧数异常")

if __name__ == "__main__":
    sens_file = "../ScanNetv2/scene0000_00/scene0000_00.sens"
    if len(sys.argv) > 1:
        sens_file = sys.argv[1]
    
    print(f"读取文件: {sens_file}\n")
    read_sens_header(sens_file)
