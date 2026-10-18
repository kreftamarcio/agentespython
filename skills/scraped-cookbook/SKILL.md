---
name: cookbook
description: Essência otimizada do repositório google-gemini/cookbook para raciocínio ágil com Google Gemini / Antigravity com economia de tokens.
---

# COOKBOOK - Extrato de Engenharia de IA

> **Token Economy Metrics:**
> - Tokens Brutos Originais: ~15,702
> - Tokens Compactados Otimizados: ~4,572
> - Redução de Tokens: **70.9% economizados**
> - Otimizado para: Google Gemini Pro & Antigravity IDE

---

## Arquivo de Referência: `examples/prompting/README.md`

# Prompting Examples

This directory contains a collection of examples demonstrating various prompting techniques for use with the Gemini API. Each notebook focuses on a specific approach to guide the model's output and achieve desired results.

## Notebooks

Here's a breakdown of the notebooks available and the concepts they cover:

*   **[`Add_prefixes.ipynb`](./Add_prefixes.ipynb):** Shows how to use prefixes to structure prompts for clearer model responses.
   
*   **[`Adding_context_information.ipynb`](./Adding_context_information.ipynb):** Shows how to provide context for more relevant and accurate responses.

*   **[`Basic_Classification.ipynb`](./Basic_Classification.ipynb):** Demonstrates how to use prompting for classification tasks, categorizing content.

*   **[`Basic_Code_Generation.ipynb`](./Basic_Code_Generation.ipynb):** Demonstrates basic code generation, including error handling and generating code snippets.

*   **[`Basic_Evaluation.ipynb`](./Basic_Evaluation.ipynb):** Shows how to use the LLM for evaluation, providing feedback and grading of text.

*   **[`Basic_Information_Extraction.ipynb`](./Basic_Information_Extraction.ipynb):** Demonstrates extracting information from text and returning it in a defined structure.

*   **[`Basic_Reasoning.ipynb`](./Basic_Reasoning.ipynb):** Demonstrates instructing the model to solve reasoning problems.

*   **[`Chain_of_thought_prompting.ipynb`](./Chain_of_thought_prompting.ipynb):** Guides the model through intermediate reasoning steps for complex problems.

*   **[`Few_shot_prompting.ipynb`](./Few_shot_prompting.ipynb):** Provides a few input-output examples to guide the model.

*   **[`Providing_base_cases.ipynb`](./Providing_base_cases.ipynb):** Shows how providing base cases can influence the output.

*   **[`Role_prompting.ipynb`](./Role_prompting.ipynb):** Demonstrates how to assign a specific role to the model to influence responses.

*   **[`Self_ask_prompting.ipynb`](./Self_ask_prompting.ipynb):** Demonstrates a technique where the model asks itself questions to help answer the query.
*   **[`Basic_Code_Review.ipynb`](./Basic_Code_Review.ipynb):** Demonstrates using Gemini for code review (feedback, debugging, and optimization suggestions).
      
*   **[`Zero_shot_prompting.ipynb`](./Zero_shot_prompting.ipynb):** Demonstrates prompting the model *without* any specific examples.

## General Tips

*   **Experiment:** The best way to learn prompting is to experiment.
*   **Iterate:** Prompt engineering is often an iterative process.
*   **Explore Other Techniques:** The "Next steps" section of many of these notebooks encourages exploring other examples in the repository.

---
## Arquivo de Referência: `examples/prompting_techniques/README.md`

# Prompting techniques

This folder contains advanced examples and patterns for prompt engineering using the Gemini API.

---
## Arquivo de Referência: `README.md`

# Welcome to the Gemini API Cookbook

This cookbook provides a structured learning path for using the Gemini API, focusing on hands-on tutorials and practical examples.

**For comprehensive API documentation, visit [ai.google.dev](https://ai.google.dev/gemini-api/docs).**
<br><br>
**For Gemma quickstarts and examples, check out the [Gemma cookbook](https://github.com/google-gemma/cookbook).**
<br><br>

---
> **Gemini 4 Argon**: Build with our frontier reasoning model featuring long decode continuation up to 1M output tokens (in a unified 1M input-output context window) and tunable thinking levels (`low`, `medium`, `high`). Get started with the [Get Started](./quickstarts/Get_started.ipynb)  and [Thinking](./quickstarts/Get_started_thinking.ipynb)  guides, including the [migration guide](https://colab.research.google.com/github/google-gemini/cookbook/blob/main/quickstarts/Get_started.ipynb#gemini4migration).
>
> **Gemini 3.8 Flash**: Our most intelligent Flash model, engineered for long-horizon software engineering, autonomous agents, and complex enterprise workflows. Get started with the [Get Started](./quickstarts/Get_started.ipynb)  and the [thinking](./quickstarts/Get_started_thinking.ipynb)  guides.
>
> **🎙️ Gemini 3.8 TTS & Custom Voices**: Generate expressive single- and multi-speaker speech with [Gemini 3.8 TTS](./quickstarts/Get_started_TTS.ipynb) , and design custom voices from text or replicate voices from audio with the new [Voices guide](./quickstarts/Get_Started_Voices.ipynb) !
>
> **Omni Flash**: The Nano Banana of video editing is here! Learn how to call the model using the interactions API, edit videos with natural language and more [here](./quickstarts/Get_started_Omni.ipynb) !
> 
> **🍌 Nano-Banana 2.1**: Go bananas with our latest image generation model: **Nano-Banana 2.1**. Get started [here](./quickstarts/Get_Started_Nano_Banana.ipynb)  with 512px, thinking, search and image grounding, and a ton of examples!
> 
> **🎶 Lyria 3.5**: Channel your inner composer with **Lyria 3.5**. Get started [here](./quickstarts/Get_started_Lyria.ipynb)  with full song generation, image-to-music, and a ton of examples!
> 
> **Agents API**: Create and run your custom agents using the new [Antigravity agent](./quickstarts/Get_started_managed_agents.ipynb) !
>
---

## Navigating the Cookbook

This cookbook is organized into two main categories:

1.  **[Quick Starts](https://github.com/google-gemini/cookbook/tree/main/quickstarts/):**  Step-by-step guides covering both introductory topics ("[Get Started](./quickstarts/Get_started.ipynb) ") and specific API features.
2.  **[Examples](https://github.com/google-gemini/cookbook/tree/main/examples/):** Practical use cases demonstrating how to combine multiple features.

We also showcase **Demos** in separate repositories, illustrating end-to-end applications of the Gemini API.
<br><br>

## What's New?

Here are the recent additions and updates to the Gemini API and the Cookbook: 
* **Gemini 4 Argon**: Our flagship frontier reasoning model built for complex software engineering, deep mathematical and scientific problem solving, autonomous multi-step agents, and long decode continuation up to 1M output tokens. Learn how to build with `gemini-4-argon` in the [Get Started guide](./quickstarts/Get_started.ipynb) .
* **🎙️ Gemini 3.8 TTS, Voice Design & Voice Replication**: Generate expressive single- and multi-speaker speech with the [TTS quickstart](./quickstarts/Get_started_TTS.ipynb) , and design custom voices from text or replicate voices from audio with [Voices (Voice Design & Replication)](./quickstarts/Get_Started_Voices.ipynb) .
* **Gemini 3.8 Flash**: Our most intelligent Flash model, engineered for long-horizon software engineering, autonomous agents, and complex enterprise workflows. Learn how to build with the model in the [Getting started cookbook](./quickstarts/Get_started.ipynb) .
* **Gemini 3.5 Flash-Lite**: The fastest, lowest-cost model in the 3.5 family. Outperforms prior Flash-Lite generations for high-throughput execution. Learn more in the [Getting started cookbook](./quickstarts/Get_started.ipynb) .
* **Omni Flash**: Get started with conversational video generation and editing using Gemini Omni Flash and the Interactions API in the [Omni Flash guide](./quickstarts/Get_started_Omni.ipynb)! 
* **Agents API**: Create and run agents using the [Antigravity agent](./quickstarts/Get_started_managed_agents.ipynb)  in a controlled environment.
* **Webhooks**: Get real-time notifications for async operations like batch jobs and video generation with the [Webhooks quickstart](./quickstarts/Webhooks.ipynb) .
* **Inference tiers**: Learn how to use the Priority and Flex tiers in the [Inference tiers guide](./quickstarts/Inference_tiers.ipynb)  to help you balance speed, cost, and reliability.
* **🎶 Lyria 3.5 & Lyria RealTime**: Convert your ideas into [songs](./quickstarts/Get_started_Lyria.ipynb)  with full control over the music structure, or generate interactive live music streams with [Lyria RealTime](./quickstarts/Get_started_LyriaRealTime.ipynb) !
* **🍌 Nano-Banana 2.1 & Pro:** Use [Gemini's native image generation](./quickstarts/Get_Started_Nano_Banana.ipynb)  capabilities to edit images with high consistency or generate visual stories. Experience **Nano-Banana 2** for high speed or **Nano-Banana Pro** for 4K quality—both now with thinking and search grounding!
* **File Search:** Discover how to ground generations in your own data in a hosted RAG system with the [File Search quickstart](./quickstarts/File_Search.ipynb) . 
* **Grounding with Google Maps:** Get started using factual geographical data from 📍 Google Maps in your apps! See the Google Maps section of the [Grounding Guide](./quickstarts/Grounding.ipynb) .
* **Gemini Robotics-ER 1.5**: Learn about this new Gemini model specifically for spatial understanding and reasoning for [robotics applications](./quickstarts/gemini-robotics-er.ipynb). 
* **Gemini Transcribe**: Transcribe a

... [Conteúdo excedente compactado para economia de tokens] ...

---
## Arquivo de Referência: `examples/Apps_script_and_Workspace_codelab/README.md`

# Gemini API and Google Workspace Codelab

These are the final, accompanying files for the [Automate Google Workspace tasks with the Gemini API
](https://codelabs.developers.google.com/codelabs/gemini-workspace) codelab. This codelabs shows you how to
connect to the Gemini API using Apps Script, and uses the function calling, vision and text capabilities to automate
Google Workspace tasks - summarising a document, analyzing a chart, sending an email and generating some slides directly. All of this is done from a free text input.

Please read and follow along with the main codelab, and if you get stuck you can load these files directly.

This workshop was featured at [Google I/O 2024](https://io.google/2024/).

---
## Arquivo de Referência: `examples/README.md`

# Gemini API Examples

This folder contains a collection of examples for the Gemini API. These are advanced examples and might be quite complex as they often use one of more Gemini capabilities.

For introductions to those features it is recommended to start with the [Quickstarts](../quickstarts/) guides, and the [Get started](../quickstarts/Get_started.ipynb) one in particular.
<br><br>

### Integrations

* [Personalized Product Descriptions with Weaviate](../examples/weaviate/personalized_description_with_weaviate_and_gemini_api.ipynb): Load data into a Weaviate vector DB, build a semantic search system using embeddings from the Gemini API, create a knowledge graph and generate unique product descriptions for personas using the Gemini API and Weaviate.
* [Similarity Search using Qdrant](../examples/qdrant/Qdrant_similarity_search.ipynb): Load website data, build a semantic search system using embeddings from the Gemini API, store the embeddings in a Qdrant vector DB and perform similarity search using the Gemini API and Qdrant.
* [Movie Recommendation using Qdrant](../examples/qdrant/Movie_Recommendation.ipynb): Process and embed a large movie dataset with the Gemini API, index movie vectors in Qdrant, and build a semantic movie recommender that finds similar movies based on user queries using vector similarity search.
* [MLflow Tracing for Observability](../examples/mlflow/MLflow_Observability.ipynb): Utilize MLflow tracing to capture detailed information about your interactions with Google GenAI APIs.
* [Cross-modal Retrieval with Gemini Embedding and Haystack](../examples/haystack/Gemini_Embedding_Haystack_Crossmodal_Retrieval.ipynb): Use Gemini Embedding 2 with Haystack for textual retrieval, RAG, and cross-modal retrieval across text, images, video, and PDFs.
<br><br>

### Folders

* [Prompting examples](./prompting/): A directory with examples of various prompting techniques. 
* [JSON Capabilities](./json_capabilities/): A directory with guides containing different types of tasks you can do with JSON schemas.
* [Automate Google Workspace tasks with the Gemini API](./Apps_script_and_Workspace_codelab/): This codelabs shows you how to connect to the Gemini API using Apps Script, and uses the function calling, vision and text capabilities to automate Google Workspace tasks - summarizing a document, analyzing a chart, sending an email and generating some slides directly. All of this is done from a free text input.
* [Langchain examples](./langchain/): A directory with multiple examples using Gemini with Langchain.
* [Prompting techniques](./prompting_techniques/): A directory containing advanced examples and patterns for prompt engineering.

---
## Arquivo de Referência: `examples/chromadb/README.md`

# ChromaDB integration

This [tutorial](./Vectordb_with_chroma.ipynb) demonstrates how to use the Gemini API to create a vector database and retrieve answers to questions from the database using [ChromaDB](https://docs.trychroma.com/){:.external}, an open-source Python tool that creates embedding databases.

---
## Arquivo de Referência: `examples/google-adk/README.md`

# Gemini API Google Agent Development Kit (ADK) Examples
<html>
    
      
    
    
      An open-source, code-first Python toolkit for building, evaluating, and deploying sophisticated AI agents with flexibility and control.
    
    
      Important Links:
      <a href="https://github.com/google/adk-python/">Repo</a>,
      <a href="https://google.github.io/adk-docs/">Docs</a> &
      <a href="https://github.com/google/adk-samples">Samples</a>.
    
</html>

Agent Development Kit (ADK) is designed for developers seeking fine-grained
control and flexibility when building advanced AI agents that are tightly
integrated with services in Google Cloud. It allows you to define agent
behavior, orchestration, and tool use directly in code, enabling robust
debugging, versioning, and deployment anywhere – from your laptop to the cloud.

---

---
## Arquivo de Referência: `examples/haystack/README.md`

# Gemini API Haystack Examples

This is a collection of examples for the Gemini API used with [Haystack](https://haystack.deepset.ai/).

* [Cross-modal Retrieval with Gemini Embedding and Haystack](https://github.com/google-gemini/cookbook/blob/main/examples/haystack/Gemini_Embedding_Haystack_Crossmodal_Retrieval.ipynb): Use Gemini Embedding 2 with Haystack for textual retrieval, RAG, and cross-modal retrieval across text, images, video, and PDFs.

---
## Arquivo de Referência: `examples/iot/esp32/voice_led_controller/README.md`

# Voice-Controlled LED Ring with the ESP32

This Arduino-based application demonstrates how to capture audio from a microphone, send it to the Gemini API for processing, and control an LED ring based on the API's response.

## Prerequisites

* Arduino IDE
* ESP32 development board
* MAX9814 Microphone module
* Push button
* LED (connected to `LED_PIN`)
* Adafruit NeoPixel ring (connected to `NEOPIXEL_PIN`)
* SD card module (connected to `SD_CS`)
* WiFi network
* [Google Gemini API key](http://aistudio.google.com/app/apikey)

## Hardware Setup



* **MAX9814 Microphone Module -> ESP32**
    * GND -> GND
    * VDD + GAIN (connected together) -> 3.3V
    * OUT -> IO34

* **SD Card Adapter -> ESP32**
    * CS -> IO5
    * SCK -> IO18
    * MOSI -> IO23
    * MISO -> IO19
    * VCC -> 3.3V
    * GND -> GND

* **Button -> ESP32**
    * One end to GND
    * One end split with 10k resistor to 3.3V and IO32

* **LED -> ESP32**
    * Connect the LED's anode (longer leg) to IO33 via a current-limiting resistor (e.g., 10k ohms).
    * Connect the LED's cathode (shorter leg) to GND.

* **Adafruit NeoPixel ring -> ESP32**
    * Connect the NeoPixel's data input pin to IO15.
    * Connect the NeoPixel's VCC pin to 5V.
    * Connect the NeoPixel's GND pin to GND.

* **ESP32 Power:** Ensure the ESP32 is powered via USB or an external 5V source.

## Software Setup

1.  Install the Arduino IDE and the ESP32 board support package.
2.  Install the following Arduino libraries:
    * WiFi
    * FS
    * SD
    * HTTPClient
    * ArduinoJson
    * Adafruit NeoPixel
3.  Load the provided code.
4.  Configure the following variables in the code:
    * `SSID`: Your WiFi network SSID.
    * `PASSWORD`: Your WiFi network password.
    * `API_KEY`: Your Google Gemini API key.
5.  Upload the code to your ESP32 board.

## Usage

1.  Power on the ESP32 board.
2.  Press the push button.
3.  Speak a sentence into the microphone.
4.  The LED will turn on while recording and turn off when finished.
5.  The application will record the audio, convert it to base64, create a JSON request, send it to the Gemini API, and process the response.
6.  The Gemini API will analyze the audio and respond with instructions to control the LEDs.
7.  The NeoPixel ring will either toggle on/off or change colors based on the spoken request.

## Functionality

* **Audio Recording:** The application records audio for a specified duration when the button is pressed and saves it as a WAV file on the SD card.
* **Base64 Encoding:** The audio data is encoded in base64 format for transmission to the Gemini API.
* **Gemini API Interaction:** The application sends a JSON request to the Gemini API with the base64 encoded audio data and instructions.
* **LED Control:** The application interprets the API's response and controls the LED and NeoPixel ring accordingly.
* **Function Calling:** The Gemini api utilizes function calling to allow for the control of the LED's.

## Code Structure

* `setup()`: Initializes the hardware, WiFi, and serial communication.
* `setupWifi()`: Connects to the WiFi network.
* `toggleLights()`: Turns the NeoPixel ring on or off while also handling color changes.
* `recordAudio()`: Records audio from the microphone and saves it to the SD card.
* `writeWavHeader()`: Writes the WAV file header.
* `base64Encode()`: Encodes binary data to base64.
* `createAudioJsonRequest()`: Creates the JSON request for the Gemini API.
* `sendAudio()`: Sends the JSON request to the Gemini API and processes the response.
* `saveAudioString()`: Saves the base64 encoded audio to the SD card.

## Notes

* Ensure that your WiFi network has internet access.
* Verify that your Gemini API key is valid.
* Adjust the `RECORD_DURATION` constant to change the recording length. Longer durations may be too much for the limited memory of the ESP32.
* Adjust the `NEOPIXEL_COUNT` constant to match the amount of neopixels you have.
* The `jsonBufferSize` may need to be adjusted depending on the length of the audio recording.
* The application uses an insecure WiFi client for simplicity. For production use, consider using a secure connection.
* The application disables brownout detection and watchdog timers. This is for testing purposes and may not be suitable for production environments.
