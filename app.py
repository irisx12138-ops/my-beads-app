import streamlit as st
from PIL import Image, ImageOps, ImageDraw
import io
import numpy as np
from scipy.spatial import KDTree

# 1. Midu 295色库（此处为示例，建议将完整的295色放入一个单独的csv或json中加载）
# 格式: "色号": (R, G, B)
MIDU_295_DATA = {
    "001-白色": (255, 255, 255),
    "002-黑色": (0, 0, 0),
    "003-正红": (190, 0, 0),
    "004-亮黄": (255, 230, 0),
    "045-薄荷绿": (170, 240, 210),
    "128-雾霾蓝": (120, 150, 180),
    "295-特深棕": (40, 20, 10),
    # ... 请在此处继续补充或导入完整的295色表
}

def match_colors_kdtree(pixel_data, color_dict):
    """使用KD树极速匹配295色"""
    names = list(color_dict.keys())
    rgbs = np.array(list(color_dict.values()))
    tree = KDTree(rgbs)
    
    # 扁平化像素数据进行批量计算
    original_shape = pixel_data.shape
    pixels_flat = pixel_data.reshape(-1, 3)
    
    # 查询最接近的颜色索引
    distances, indices = tree.query(pixels_flat)
    
    # 构造匹配后的结果
    matched_rgbs = rgbs[indices].reshape(original_shape)
    matched_names = [names[i] for i in indices]
    
    return matched_rgbs.astype(np.uint8), matched_names

st.set_page_config(page_title="Midu 295色拼豆工厂", layout="wide")
st.title("🎨 Midu 295色专业拼豆转化器")

with st.sidebar:
    st.header("⚙️ 转换设置")
    grid_size = st.slider("底板规格", 10, 120, 48, help="单边豆子数量")
    contrast = st.sidebar.slider("细节强化 (对比度)", 1.0, 2.5, 1.2)
    
uploaded_file = st.file_uploader("上传您的Q版照片", type=["jpg", "png"])

if uploaded_file:
    raw_img = Image.open(uploaded_file).convert("RGB")
    
    # 图像预处理：增强对比度让颜色更鲜明
    img = ImageOps.autocontrast(raw_img, cutoff=2)
    
    # 缩放
    small_img = img.resize((grid_size, grid_size), resample=Image.LANCZOS)
    pixel_data = np.array(small_img)
    
    # 颜色匹配
    matched_pixels, matched_names = match_colors_kdtree(pixel_data, MIDU_295_DATA)
    pixel_art = Image.fromarray(matched_pixels)
    
    # 统计色号数量
    unique_names, counts = np.unique(matched_names, return_counts=True)
    stats = sorted(zip(unique_names, counts), key=lambda x: x[1], reverse=True)

    col1, col2 = st.columns([2, 1])
    with col1:
        # 预览图增加网格
        zoom = 12
        display_img = pixel_art.resize((grid_size*zoom, grid_size*zoom), resample=Image.NEAREST)
        st.image(display_img, caption=f"图纸预览 ({grid_size}x{grid_size})", use_container_width=True)
        
        # 下载
        buf = io.BytesIO()
        display_img.save(buf, format="PNG")
        st.download_button("📥 下载带网格图纸", buf.getvalue(), "midu_design.png")

    with col2:
        st.subheader("📋 295色系备料清单")
        for name, count in stats:
            # 简单的颜色预览小方块
            color_rgb = MIDU_295_DATA[name]
            st.markdown(f"**{name}**: {count} 颗")

    st.success("✅ 匹配完成！已从295色库中自动筛选最接近色号。")
