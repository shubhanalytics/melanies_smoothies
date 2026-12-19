import streamlit as st
from snowflake.snowpark.functions import col
from cryptography.hazmat.primitives import serialization

st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")
st.write("Choose the fruits you want in your custom Smoothie!")

name_on_order = st.text_input("Name on Smoothie:")
st.write("The name on your smoothie will be:", name_on_order)

@st.cache_resource
def get_snowflake_session():
    cfg = st.secrets["connections"]["snowflake"]
    passphrase = cfg.get("private_key_passphrase")

    key = serialization.load_pem_private_key(
        cfg["private_key"].strip().encode(),
        password=passphrase.encode() if passphrase else None,
    )
    private_key_bytes = key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    conn = st.connection("snowflake", private_key=private_key_bytes)
    return conn.session()

session = get_snowflake_session()

# Load fruit names as a plain Python list
fruit_df = session.table("smoothies.public.fruit_options").select(col("FRUIT_NAME"))
fruit_list = fruit_df.to_pandas()["FRUIT_NAME"].tolist()

ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_list,
    max_selections=5,
)

if ingredients_list:
    ingredients_string = " ".join(ingredients_list)

    if st.button("Submit Order"):
        if not name_on_order.strip():
            st.warning("Please enter a name for the smoothie.")
        else:
            session.sql(
                "INSERT INTO smoothies.public.orders (ingredients, name_on_order) VALUES (?, ?)",
                params=[ingredients_string, name_on_order.strip()],
            ).collect()
            st.success(f"Your Smoothie is ordered, {name_on_order}!", icon="✅")
