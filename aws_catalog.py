# AWS T3 public reference rates, Linux/Unix, N. Virginia; consulted 2026-12-05.
# https://aws.amazon.com/ec2/instance-types/t3/
CATALOG={'t3.micro':(2,1,.0104),'t3.small':(2,2,.0209),'t3.medium':(2,4,.0418),'t3.large':(2,8,.0835),'t3.xlarge':(4,16,.167),'t3.2xlarge':(8,32,.334),'m5.large':(2,8,.096),'m5.xlarge':(4,16,.192),'c5.large':(2,4,.085),'c5.xlarge':(4,8,.17),'r5.large':(2,16,.126),'r5.xlarge':(4,32,.252)}
# Non-T3 rates and regional multipliers are illustrative scenario assumptions, not verified AWS quotes.
REGIONS={'us-east-1 (reference)':1.,'ap-south-1 (scenario)':1.20,'eu-west-1 (scenario)':1.15}
BASELINE={'t3.micro':.10,'t3.small':.20,'t3.medium':.20,'t3.large':.30,'t3.xlarge':.40,'t3.2xlarge':.40}
