
# Import Python packages
import streamlit as st, os 
from snowflake.snowpark.functions import col
from snowflake.snowpark.functions import col, when_matched

# Connect to Snowflake
conn = st.connection("snowflake")
session = conn.session()

# Application title
st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")

st.write(
    """
    Choose the fruits you want in your custom Smoothie!
    """
)

# Capture customer name
name_on_order = st.text_input("Name on Smoothie:")

st.write("The name on your smoothie will be:", name_on_order)

# Fetch available fruits
my_dataframe = session.table(
    "smoothies.public.fruit_options"
).select(col("FRUIT_NAME"))

# Ingredient selection
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    my_dataframe,
    max_selections=5
)

# Submit smoothie order
if ingredients_list:

    ingredients_string = " ".join(ingredients_list)

    time_to_insert = st.button("Submit Order")

    if time_to_insert:

        if not name_on_order.strip():
            st.warning("Please enter your name before placing the order.")

        else:
            my_insert_stmt = """
                INSERT INTO smoothies.public.orders
                (ingredients, name_on_order)
                VALUES (?, ?)
            """

            session.sql(
                my_insert_stmt,
                params=[ingredients_string, name_on_order.strip()]
            ).collect()

            st.success(
                f"Your Smoothie is ordered, {name_on_order}!",
                icon="✅"
            )

#New section to display smoothiefroot nutrition information
import requests  
smoothiefroot_response = requests.get("[https://my.smoothiefroot.com/api/fruit/watermelon](https://my.smoothiefroot.com/api/fruit/watermelon)")  
#st.text(smoothiefroot_response.json())
sf_df = st.dataframe(data=smoothiefroot_response.json(),use_container_width = True)
