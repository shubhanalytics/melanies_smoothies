# Import python packages
import streamlit as st, os, tempfile
from snowflake.snowpark.functions import col, when_matched
from cryptography.hazmat.primitives import serialization

# Write directly to the app
st.title(f":cup_with_straw: Customize Your Smoothie! :cup_with_straw: ")
st.write(
  """Choose the fruits you want in your custom Smoothie!.
  """
)

name_on_order = st.text_input("Name on Smoothie:")
st.write("The name on your smoothie will be:", name_on_order)

@st.cache_resource
def get_snowflake_session():
    pem = st.secrets["connections"]["snowflake"]["private_key"]
    passphrase = st.secrets["connections"]["snowflake"].get("private_key_passphrase")

    key = serialization.load_pem_private_key(
        pem.strip().encode(),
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

result = session.sql("""
    SELECT CURRENT_USER(), CURRENT_ACCOUNT(), CURRENT_ROLE()
""").collect()

st.write(result)

my_dataframe = session.table("smoothies.public.fruit_options").select(col('FRUIT_NAME'))
#st.dataframe(data=my_dataframe, use_container_width=True)


ingredients_list = st.multiselect(
    "Choose upto 5 ingredients:",
    my_dataframe
)

if ingredients_list:

    ingredients_string = ''

    for fruit_chosen in ingredients_list:
        ingredients_string += fruit_chosen + ' '

    #st.write(ingredients_string)

    my_insert_stmt = """ insert into smoothies.public.orders(ingredients, name_on_order)
                    values ('""" + ingredients_string + """','"""+name_on_order+ """')"""

    st.write(my_insert_stmt)
    #st.stop()
    time_to_insert = st.button('Submit Order')

    if time_to_insert:
        session.sql(my_insert_stmt).collect()
        st.success(f'Your Smoothie is ordered, {name_on_order}!', icon="✅")






