---
title: "转案进度功能说明："
filename: "prefix_4c6b46b11ae1a5af8ef2ff40de487513.md"
category_path: "申学邦/学生服务/转案进度"
level_1: "申学邦"
level_2: "学生服务"
level_3: "转案进度"
doc_type: "help_article"
source: "申学邦系统使用手册"
tags: ["转案流程", "任务管理", "进度计算"]
---

# 转案进度功能说明：
##### 转案进度是用于管理已签约学生整体服务进度的工具，管理人员可以通过转案进度查看学生转案目前处于哪个阶段以及具体每个阶段任务的完成情况，同时支持对任务进行修改和分配。

##### 转案进度百分比如何自动计算

1. 单类任务进度百分比=转案实际完成数 / 产品约定任务数 * 设置的权重百分比

2. 转案总进度=单类任务进度相加

# 转案进度使用流程说明：
第一步：由管理员完成产品的转案流程设置
第二步：销售签约学生，创建对应的合同和回款
第三步：后端主管将即将转案任务转为在办任务，并进行任务分配
第四步：后端顾问老师、文案老师等根据任务清单完成任务
第五步：后端主管确认任务完成情况并及时结案关闭转案任务

![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_443b009cea0d3623871dda429f004f46.png)

# 一、转案流程设置
系统可以根据不同的产品来创建不同的转案流程，当客户签约某个产品之后，系统可以根据产品的转案流程设置生成一条即将转案的任务，方便后端老师进行任务的分配和跟进。
1、产品转案流程设置
产品转案流程设置包含阶段、任务数、默认负责人、服务流程方案和材料清单。
阶段：指这个产品包含哪几个服务阶段，比方常见的信息收集阶段、定校阶段、文书阶段、申请阶段等。
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_dd3b5f774e2b22d1700479585f5f7e9b.png)
任务数：指这个阶段包含的任务数量，比方定校阶段包含5个定校任务，文书阶段包含10个文书任务，任务数在后端主管分配任务时可以进行修改。
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_bcf49245d1110f088b11d1aaeb11901a.png)
默认负责人：指这个阶段的任务默认是哪个老师或者某个角色负责进行完成，负责人后端主管分配任务时可以进行修改。
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_caf3a374d7d78e1ac36f8f9272808a45.png)
服务流程方案：这这个阶段具体的服务流程，比方信息收集阶段可以分为完善个人信息、补充学生背景材料、了解意向国家，院校及专业方向。
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_9aaebbcb247f10065c5fca5817dbe218.png)
材料清单：对应阶段的材料搜集任务。
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_e56e4c9939ff6ce3186e83f481a7cd53.png)
通过对产品转案流程设置的了解，我们设置的顺序应该是先创建材料清单任务，再创建服务流程方案，最后创建产品转案流程。

## 1.1创建材料清单
可以在服务-材料清单版块或者服务-流程设置-材料清单设置创建材料清单
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_dec3afe4a518125205c63941b627399d.png)

![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_e1bf31ba66544b37fb2a457360bb521b.png)

设置材料清单：如果设置了必传材料，必传材料未上传的情况下，该材料关联的任务无法点击完成
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_8fa66a3ad102c38faff676fc2ed96a79.png)

## 1.2创建服务流程方案
点击：服务-流程设置-服务流程设置-新建流程
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_85bd3846b04101d3e613ddd08313a4ac.png)

## 1.3创建产品转案流程
点击：合同-产品管理-新建/编辑产品-开启自动业务流
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_4c6b51384a4b1b33d2abfa4b1caa8ccf.png)

## 1.4如何创建产品转案流程模板
创建好产品转案流程后，可以将该流程保存为模板，在新建或者编辑其他产品时可以直接使用该模板，选择使用模板后可以直接保存或者在模板上进行修改再保存。
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_c9b49d4b2e39e50d3a121b90c5331014.png)
新建/编辑产品，选择阶段要求模板
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_d151b1c2e9e8718d7b6a611c4720e9ea.png)
修改后进行保存
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_029a30e04f681f2c116fa46e4c67dbb2.png)

## 1.5自动创建转案流程设置
点击：服务-转案进度-设置-转案流程设置，可以设置创建合同审批通过后或回款审批通过后，自动创建即将转案任务。
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_8a7c1bd77d92b1281d25a96008f02c54.png)
设置合同审批通过或者回款审批通过后，自动创建即将转案
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_6690aeb438a7faa62ca4dce4cda123cb.png)

# 二、创建转案任务
方式一：打开通过合同/回款自动创建即将转案
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_a5c4d03a1eb1fc61c76d2fee83860f97.png)
签约后自动生成即将转案
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_fa4069d4c6175ab19c62f6c07dcc976a.png)

方式二：如未开通合同/回款自动创建即将转案，可以点击合同/回款操作界面的转案，手动生成一条即将转案
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_cb3f98d952f71d8c7f2567098cd91835.png)
手动生成的即将转案
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_e37a6712f4fdc247234f53a80ac91be7.png)

方式三：在服务-转案进度页面，新增转案（新增转案只能针对客户明细里面的学生进行新增，不支持给招生线索管理里面的学生进行新增转案）
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_5329340c38764c3d586f06060f49ab3b.png)
新增转案创建的即将转案
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_0acb9c246e9cd42eefac0fff93da1834.png)

# 三、转案流程如何转为在办
点击：服务-转案进度-即将转案-找到该学生的即将转案-转为在办-设置入学年份
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_f699d0f4bd9d294bc618cf7de246c33f.png)

修改并分配转案任务，并设置截止日期，也可以取消后面再设置。分配后负责人会收到任务的微信消息提醒。
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_bf8be2c649c3d85f5e2298f8b9d44049.png)

# 四、如何分配任务
点击分配任务，修改任务、任务数，并设置负责人和截止日期
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_3ec97f05b952fbd1f45c503ae256b901.png)

对应负责人收人任务微信提醒
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_fd23c866fcb5802785ef764531702b18.png)

# 五、材料清单模块使用
## 5.1 如何编辑材料清单任务（设置上传材料任务DDL）
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_44d059e022ea839e8fdbb95c8e4b2e44.png)

## 5.2 如何上传材料
方式一：通过分享按钮，将材料清单任务分享给学生，学生通过扫码或者链接上传材料
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_4211cdddaf77ddbbc3768ed432044740.png)

方式二：点击材料清单，上传按钮进行上传
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_2d027ce8ca44a4296ff7c8174f1d05c7.png)

方式三：点击转案列表页，材料进度进行上传
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_b22a7d99799283c3217ef3a1bf18b54b.png)

方式四：点击转案详情页，可以从学生已上传的附件中进行选择，或者上传新的文件
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_193238422d4bed50ef45679d83d0040f.png)

方式五：转案详情页点击材料板块进行上传
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_1e38c884a5cdbff7b3038ab5ea4211c8.png)

## 5.3 如何审核材料
点击转案详情，找到任务清单里面的材料上传任务，点击审核（只有在后台设置了需要审核的材料才会出现审核按钮）
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_f59e57f792674fc976fcedb42067aea5.png)

# 六、如何完成定校/申请/offer任务
方式一：在客户明细，学生详情页，增加学生定校/申请/录取时，关联学生的合同/回款信息
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_db264e95db9411f86f11edc217255908.png)

方式二：点击转案详情定校板块，可以通过新增定校或者编辑已选定校关联合同/回款信息
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_eaa8fba48af87f809833a2ce669194ff.png)

方式三：定校后可以在转案列表进度查看位置查看任务完成情况
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_a857969a9d9c5b209ac75f50707410ee.png)

点击数字可以进入详细定校任务完成情况，新增/编辑定校关联合同/回款，同时可以修改定校完成状态
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_3c0b0140ca29e2b595d5263f0f5a74e1.png)

# 七、如何完成文书任务
## 7.1 如何设置文书任务截止日期
方式一：点击文书任务详情，修改截止日期
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_d5de281222327b6b2a14e38ef55f94b1.png)
编辑文书任务详情
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_6070e6a280d02b6a29f583c5793d05fb.png)

方式二：点击修改，编辑文书基本信息和截止日期
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_f5078a4cd80acdb19df2dc19fdaf4f1f.png)

## 7.2 如何设置文书提醒方式
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_726bd0b8867f5fb6ea6f2f47f50061a7.png)

批量设置文书提醒抄送人员
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_61e0b8d1c7dc832ba60104d4f6938be7.png)
打开默认抄送提醒开关，并设置提醒人员
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_a87f85c98b31ef9a98039e80d685e20e.png)

## 7.3 如何上传文书
方式一：点击文书任务，上传
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_691466dc7b2c097cad8e108c4df093e7.png)

方式二：转案详情页，点击文书板块上传文书
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_2af38ab48aeb03c68aed3fe1c0707697.png)

## 7.4 如何定稿
点击文书任务的上传，点击定稿
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_e2ad07da7d927b0b18efe0258130e2de.png)

# 八、如何完成任务清单和阶段任务
## 8.1 如何点击完成各阶段的任务清单
点击转案详情，选择各阶段下的任务清单，可以单个点击完成或者选择批量完成（如果该任务下有必传材料未上传，则无法点击完成）
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_9b8dffdf91a115c71cdf190f31ba63ab.png)

## 8.2 如何上传任务完成结果
点击转案详情，选择任务清单，上传结果
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_cd0fb518454e60ec55b0e0c50aad06f2.png)

## 8.3 如何推进任务到下一阶段
点击转案详情，任务完成后点击完成进入下一阶段
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_679ead44a52895f1052c686ec8b21a14.png)

## 8.4 如何查看整体转案进入到哪一个阶段
方式一：列表页展开，可以查看任务完成进度和转案进度，完成的阶段会打勾表示
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_568ad7fca916f8b6de4c430f5d9c322c.png)

方式二：转案详情页可以查看转案进度
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_bd9e8537b4d4a0d4a1717d1dd2c6410c.png)

方式三：学生详情页，点击转案进度可以查看
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_64b44b6400d4e410a27b8d0e3f16acde.png)

# 九、如何结案
方式一：转案进度列表页点击结案
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_911fa14f1103600a30fc00484982288a.png)

方式二：转案详情页点击结案
![](https://bestu-bucket-school-alumnus.oss-cn-shanghai.aliyuncs.com/showdoc_874106b6b384e1cf78d2597b38b7ad44.png)

###### 如果这个方法仍然没有解决您的问题，请与您的商务经理联系反馈或在Applyunis对接的微信群里反馈。