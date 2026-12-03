/*
 * Fledge utilities functions for handling JSON document
 *
 * Copyright (c) 2018 Dianomic Systems
 *
 * Released under the Apache 2.0 Licence
 *
 * Author: Stefano Simonelli
 */

#include <iostream>
#include <string>
#include <vector>
#include "json_utils.h"
#include "rapidjson/document.h"

using namespace std;
using namespace rapidjson;

/**
 * Processes a string containing an array in JSON format and loads a vector of string
 *
 * @param vectorString  vector of string used by reference in which the JSON array will be loaded
 * @param JSONString    string containing an array in JSON format
 * @param Key           key of the JSON from which the array should be evaluated
 *
 */
bool JSONStringToVectorString(std::vector<std::string>& vectorString,
			      const std::string& JSONString,
			      const std::string& Key)
{
	bool success = true;

	Document JSONdoc;

	JSONdoc.Parse(JSONString.c_str());


	if (JSONdoc.HasParseError())
	{
		success = false;

	} else if (!JSONdoc.HasMember(Key.c_str()))
	{
		success = false;

	} else if (!JSONdoc[Key.c_str()].IsArray())
	{

		success = false;
	}

	if (success)
	{
		const Value &filterList = JSONdoc[Key.c_str()];
		if (!filterList.Size())
		{
			success = false;
		} else
		{
			for (Value::ConstValueIterator itr = filterList.Begin();
			     itr != filterList.End(); ++itr)
			{
				vectorString.emplace_back(itr->GetString());
			}

		}
	}

	return success;
}

string JSONescape(const std::string& subject)
{
	string escaped;
	escaped.reserve(subject.size());

	for (char c : subject)
	{
		switch (c)
		{
			case '\\':
				escaped += "\\\\";
				break;
			case '"':
				escaped += "\\\"";
				break;
			case '\n':
				escaped += "\\n";
				break;
			case '\r':
				escaped += "\\r";
				break;
			case '\t':
				escaped += "\\t";
				break;
			case '\b':
				escaped += "\\b";
				break;
			case '\f':
				escaped += "\\f";
				break;
			default:
				if (static_cast<unsigned char>(c) < 0x20)
				{
					// JSON does not allow raw control characters
					// in a string: write them as \u00XX
					char buf[8];
					snprintf(buf, sizeof(buf), "\\u%04x", static_cast<unsigned char>(c));
					escaped += buf;
				}
				else
				{
					escaped += c;
				}
				break;
		}
	}
	return escaped;
}

/**
 * Read a \u00XX escape for a control character
 *
 * @param input         The string holding the escape
 * @param pos           Position of the backslash that starts it
 * @return              The character code, 0x01 to 0x1f, or -1 if the
 *                      text at pos is not such an escape
 */
static int controlCharacterEscape(const std::string& input, size_t pos)
{
	if (pos + 5 >= input.size() || input[pos + 2] != '0' || input[pos + 3] != '0')
	{
		return -1;
	}
	int code = 0;
	for (size_t i = pos + 4; i < pos + 6; i++)
	{
		char c = input[i];
		int digit;
		if (c >= '0' && c <= '9')
			digit = c - '0';
		else if (c >= 'a' && c <= 'f')
			digit = c - 'a' + 10;
		else if (c >= 'A' && c <= 'F')
			digit = c - 'A' + 10;
		else
			return -1;
		code = code * 16 + digit;
	}
	return (code >= 0x01 && code < 0x20) ? code : -1;
}

/**
 * Return unescaped version of a JSON string
 *
 * Routine removes leading and trailing " and processes the
 * standard JSON escape sequences: \\ \" \n \r \t \b \f, and
 * \u00XX for the control characters 0x01 to 0x1f, which is how
 * JSONescape and the rapidjson Writer write them. Other Unicode
 * escapes (\uXXXX) and any unrecognised sequences are copied
 * through unchanged so that JSON text held in the string can be
 * parsed downstream.
 *
 * This is the inverse of JSONescape and of the escaping applied
 * by the rapidjson Writer.
 *
 * @param input         Input string
 * @return              Unescaped string
 */
std::string JSONunescape(const std::string& input)
{
	std::string output;
	size_t inputSize = input.size();
	output.reserve(inputSize);

	for (size_t i = 0; i < inputSize; ++i)
	{
		// skip leading or trailing "
		if ((i == 0 || i == inputSize -1) && input[i] == '"')
		{
			continue;
		}

		if (input[i] == '\\' && i + 1 < inputSize)
		{
			switch (input[i + 1])
			{
				case '\\':
					output.push_back('\\');
					++i;
					break;
				case '"':
					output.push_back('"');
					++i;
					break;
				case 'n':
					output.push_back('\n');
					++i;
					break;
				case 'r':
					output.push_back('\r');
					++i;
					break;
				case 't':
					output.push_back('\t');
					++i;
					break;
				case 'b':
					output.push_back('\b');
					++i;
					break;
				case 'f':
					output.push_back('\f');
					++i;
					break;
				case 'u':
				{
					// \u00XX for a control character other than NUL
					int code = controlCharacterEscape(input, i);
					if (code > 0)
					{
						output.push_back(static_cast<char>(code));
						i += 5;
					}
					else
					{
						output.push_back(input[i]);
					}
					break;
				}
				default:
					// Unrecognised escape: copy the backslash
					// through unchanged
					output.push_back(input[i]);
					break;
			}
		}
		else
		{
			output.push_back(input[i]);
		}
	}

	return output;
}
