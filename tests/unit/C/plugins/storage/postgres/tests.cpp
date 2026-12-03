#include <gtest/gtest.h>
#include <connection.h>
#include "gtest/gtest.h"
#include <logger.h>
#include <string.h>
#include <string>
#include <rapidjson/document.h>

using namespace std;

int main(int argc, char **argv) {
    testing::InitGoogleTest(&argc, argv);

    testing::GTEST_FLAG(repeat) = 50;
    testing::GTEST_FLAG(shuffle) = true;
    testing::GTEST_FLAG(death_test_style) = "threadsafe";

    return RUN_ALL_TESTS();
}


class RowFormatDate  {
	public:
		const char *test_case;
		const char *expected;
		bool result;

		RowFormatDate(const char *p1, const char *p2, bool p3) {
			test_case = p1;
			expected = p2;
			result = p3;
		};
};

class TestFormatDate : public ::testing::TestWithParam<RowFormatDate> {
};

TEST_P(TestFormatDate, TestConversions)
{
EXPECT_EXIT({
	Logger::getLogger()->setMinLevel("debug");

	RowFormatDate const& p = GetParam();

	char formatted_date[50] = {0};
	memset (formatted_date,0 , sizeof (formatted_date));
	bool result  = Connection::formatDate(formatted_date, sizeof(formatted_date), p.test_case);

	string test_case = formatted_date;
	string expected = p.expected;

	bool ret = test_case.compare(expected) == 0;
	if (!ret)
	{       
		cerr << "TestConversions doesn't return expected value" << endl;
		exit(1);
	}
	ret = result == p.result;

	exit(!ret); }, ::testing::ExitedWithCode(0), "");
}

INSTANTIATE_TEST_CASE_P(
	TestConversions,
	TestFormatDate,
	::testing::Values(
		// Test cases                                      Expected
		RowFormatDate("2019-01-01 10:01:01"              ,"2019-01-01 10:01:01.000000+00:00", true),
		RowFormatDate("2019-02-01 10:02:01.0"            ,"2019-02-01 10:02:01.000000+00:00", true),
		RowFormatDate("2019-02-02 10:02:02.841"          ,"2019-02-02 10:02:02.841000+00:00", true),
		RowFormatDate("2019-02-03 10:02:03.123456"       ,"2019-02-03 10:02:03.123456+00:00", true),

		RowFormatDate("2019-03-01 10:03:01.1+00:00"      ,"2019-03-01 10:03:01.100000+00:00", true),
		RowFormatDate("2019-03-02 10:03:02.123+00:00"    ,"2019-03-02 10:03:02.123000+00:00", true),

		RowFormatDate("2019-03-03 10:03:03.123456+00:00" ,"2019-03-03 10:03:03.123456+00:00", true),
		RowFormatDate("2019-03-04 10:03:04.123456+01:00" ,"2019-03-04 10:03:04.123456+01:00", true),
		RowFormatDate("2019-03-05 10:03:05.123456-01:00" ,"2019-03-05 10:03:05.123456-01:00", true),
		RowFormatDate("2019-03-04 10:03:04.123456+02:30" ,"2019-03-04 10:03:04.123456+02:30", true),
		RowFormatDate("2019-03-05 10:03:05.123456-02:30" ,"2019-03-05 10:03:05.123456-02:30", true),

		// Timestamp truncated
		RowFormatDate("2017-10-11 15:10:51.927191906"    ,"2017-10-11 15:10:51.927191+00:00", true),

		// Bad cases
		RowFormatDate("xxx",                    "", false),
		RowFormatDate("2019-50-50 10:01:01.0",  "", false)
	)
);

/**
 * Undo the SQL quoting of a literal built by Connection::jsonStringLiteral
 * and parse what PostgreSQL would be given as the jsonb value.
 *
 * @param literal	The SQL literal
 * @param decoded	The string the JSON value holds
 * @return		True if the literal is SQL quoted and holds one valid JSON string
 */
static bool decodeJsonStringLiteral(const string& literal, string& decoded)
{
	if (literal.length() < 2 || literal[0] != '\'' || literal[literal.length() - 1] != '\'')
	{
		return false;
	}
	string json;
	for (size_t i = 1; i < literal.length() - 1; i++)
	{
		if (literal[i] == '\'')
		{
			// A quote inside the literal must be doubled
			if (i + 1 >= literal.length() - 1 || literal[i + 1] != '\'')
			{
				return false;
			}
			i++;
		}
		json += literal[i];
	}
	rapidjson::Document doc;
	doc.Parse(json.c_str());
	if (doc.HasParseError() || !doc.IsString())
	{
		return false;
	}
	decoded = string(doc.GetString(), doc.GetStringLength());
	return true;
}

class TestJsonStringLiteral : public ::testing::TestWithParam<const char *> {
};

// The value stored by a json_properties update must be valid JSON that
// decodes to exactly the string that was given
TEST_P(TestJsonStringLiteral, StoresTheValueGiven)
{
	string value = GetParam();
	string decoded;
	ASSERT_TRUE(decodeJsonStringLiteral(Connection::jsonStringLiteral(value), decoded))
		<< "Not a quoted, valid JSON string: " << Connection::jsonStringLiteral(value);
	ASSERT_EQ(value, decoded);
}

INSTANTIATE_TEST_CASE_P(
	JsonPropertyValues,
	TestJsonStringLiteral,
	::testing::Values(
		"plain",
		"",
		R"(DOMAIN\jdoe)",
		R"(ns=2;s=[Prog]Global\Tag)",
		R"(C:\dir\new)",
		R"(\d+\.\d+)",
		R"(trailing\)",
		R"(say "hi")",
		R"(quote " and \ backslash)",
		"it's",
		"''",
		"line1\nline2",
		"tab\tand\x01" "control",
		R"({"asset":"PLC\node1"})"
	)
);

TEST(JsonStringLiteral, ExactText)
{
	ASSERT_EQ(R"('"DOMAIN\\jdoe"')", Connection::jsonStringLiteral(R"(DOMAIN\jdoe)"));
	ASSERT_EQ(R"('"it''s"')", Connection::jsonStringLiteral("it's"));
}
