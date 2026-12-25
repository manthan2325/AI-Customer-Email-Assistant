from pydantic import ValidationError


def generate_valid_output(model, prompt, schema):
    original_prompt = prompt
    schema_json = schema.model_json_schema()

    for attempt in range(3):
        try:
            response = model.invoke(prompt)
            content = getattr(response, "content", response)
            if isinstance(content, (str, bytes, bytearray)):
                result = schema.model_validate_json(content)
            else:
                result = schema.model_validate(content)

            print("Validation successful")
            return result
        except ValidationError as error:
            print("Validation failed")
            prompt = f"""
            Original request:
            {original_prompt}

            Your previous response was invalid.

            Required JSON schema:
            {schema_json}

            Validation errors:
            {error}

            Return only corrected JSON matching the schema.
            """

    raise ValueError("Unable to generate valid output after 3 attempts")