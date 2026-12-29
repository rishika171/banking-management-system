// Oracle implementation of Repository, using ODBC.
#pragma once
#include <memory>
#include <string>
#include "repository.h"

std::unique_ptr<Repository> makeOracleRepository(const std::string& dsn,
                                                 const std::string& user,
                                                 const std::string& password);
