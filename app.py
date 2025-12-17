import streamlit as st
from PIL import Image, ImageOps, ImageDraw
import io

# 页面配置
st.set_page_config(page_title="像素拼豆图纸工厂", layout="wide")

st.title("🧩 像素拼豆 (Perler Beads) 图纸工厂")
st.markdown("---")

# 侧边栏控制
with st.sidebar:
    st.header("🛠️ 调节参数")
    grid_size = st.slider("底板尺寸 (颗)", 10, 80, 29)
    color_num = st.slider("颜色精简", 2, 32, 12)
    show_grid = st.checkbox("显示增强网格", value=True)
    
uploaded_file = st.file_uploader("上传你的照片 (建议使用Q版、头像类图片)", type=["jpg", "png"])

if uploaded_file:
    img = Image.open(uploaded_file).convert("RGB")
    
    # 1. 预处理：增强对比度
    img = ImageOps.autocontrast(img)
    
    # 2. 核心像素化
    # 缩放到拼豆尺寸
    small_img = img.resize((grid_size, grid_size), resample=Image.NEAREST)
    # 色彩量化
    pixel_art = small_img.convert("P", palette=Image.ADAPTIVE, colors=color_num).convert("RGB")
    
    # 3. 生成预览图（放大并加网格）
    zoom_factor = 20
    preview_size = grid_size * zoom_factor
    preview_img = pixel_art.resize((preview_size, preview_size), resample=Image.NEAREST)
    
    if show_grid:
        draw = ImageDraw.Draw(preview_img)
        for i in range(0, preview_size, zoom_factor):
            draw.line([(i, 0), (i, preview_size)], fill=(128, 128, 128), width=1)
            draw.line([(0, i), (preview_size, i)], fill=(128, 128, 128), width=1)

    # 布局显示
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("原始图像")
        st.image(img, use_container_width=True)
    with col2:
        st.subheader("拼豆图纸预览")
        st.image(preview_img, use_container_width=True)
        
    # 4. 导出功能
    buf = io.BytesIO()
    preview_img.save(buf, format="PNG")
    st.download_button("📂 下载高清网格图纸", buf.getvalue(), "pattern.png", "image/png")
    
    st.success(f"图纸已生成！当前规格为 {grid_size}x{grid_size}，共需 {grid_size**2} 颗豆子。")
