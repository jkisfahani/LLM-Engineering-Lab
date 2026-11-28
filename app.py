import streamlit as st
from rag_engine import ethereum_rag
from logger import logger

st.set_page_config(
    page_title='Ethereum Research Assistant',
    page_icon='🔷',
    layout='centered'
)

st.title('🔷 Ethereum Research Assistant')
st.caption('An AI-powered assistant using Ethereum documents and RAG.')

question = st.text_input(
    'Ask a question about Ethereum:',
    placeholder='How do gas fees work on Ethereum?'
)

if st.button('Submit Question', type='primary'):
    if not question.strip():
        st.warning('Please enter a question.')
    else:
        with st.spinner('Researching your question...'):
            try:
                result = ethereum_rag(question)
                st.subheader('Answer')
                st.write(result['answer'])
                st.subheader('Retrieved Sources')

                if result['sources']:
                    for source in result['sources']:
                        with st.expander(source['id']):
                            st.write(source['text'])
                            st.caption(
                                f"Cosine distance: {source['distance']:.4f}"
                            )
                else:
                    st.info('No relevant source documents were retrieved.')

            except Exception:
                logger.exception('Streamlit request failed.')
                st.error('Unable to process your question. Please check the application log.')