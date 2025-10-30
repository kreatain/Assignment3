#!/usr/bin/env node
import * as cdk from 'aws-cdk-lib';
import { CoreStack } from '../lib/core-stack';
import { LambdaStack } from '../lib/lambda-stack';
import { ApiStack } from '../lib/api-stack';

const app = new cdk.App();

const env = {
  account: process.env.CDK_DEFAULT_ACCOUNT,
  region: process.env.CDK_DEFAULT_REGION,
};

const core = new CoreStack(app, 'CoreStack', { env });

const lambdas = new LambdaStack(app, 'LambdaStack', {
  env,
  bucket: core.bucket,
  table: core.table,
});

const api = new ApiStack(app, 'ApiStack', {
  env,
  driverFn: lambdas.driverFn,
  plotFn: lambdas.plottingFn,
});

lambdas.addDependency(core);
api.addDependency(lambdas);