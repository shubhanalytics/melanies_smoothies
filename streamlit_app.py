# Import python packages
import streamlit as st
import os
import tempfile
#from snowflake.snowpark.context import get_active_session
from snowflake.snowpark.functions import col, when_matched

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
    private_key = st.secrets["snowflake_credentials"]["private_key"]

    fd, key_path = tempfile.mkstemp(suffix=".p8")

    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(private_key.strip() + "\n")

    os.chmod(key_path, 0o600)

    conn = st.connection(
        "snowflake",
        private_key_file=key_path
    )

    return conn.session()

session = get_snowflake_session()

result = session.sql("""
    SELECT CURRENT_USER(), CURRENT_ACCOUNT(), CURRENT_ROLE()
""").collect()

st.write(result)

cnx = st.connection(
    "snowflake",
    private_key_file=key_path
)

session = cnx.session()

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






